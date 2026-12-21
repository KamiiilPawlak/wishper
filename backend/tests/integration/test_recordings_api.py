import uuid
from collections.abc import AsyncGenerator, Generator
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.recording import Recording, RecordingStatus
from app.storage.local import recording_dir


@pytest.fixture(autouse=True)
def _storage_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[None]:
    from app.core.config import get_settings

    get_settings.cache_clear()
    monkeypatch.setenv("STORAGE_PATH", str(tmp_path))
    yield
    get_settings.cache_clear()


@pytest.fixture(autouse=True)
def _process_recording_delay(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    mock = MagicMock()
    monkeypatch.setattr("app.services.ingestion.process_recording.delay", mock)
    return mock


@pytest.fixture
async def session_factory() -> AsyncGenerator[async_sessionmaker[AsyncSession]]:
    engine = create_async_engine("sqlite+aiosqlite://")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    factory = async_sessionmaker(engine, expire_on_commit=False)

    async def _override_get_db() -> AsyncGenerator[AsyncSession]:
        async with factory() as session:
            yield session

    app.dependency_overrides[get_db] = _override_get_db

    yield factory

    app.dependency_overrides.pop(get_db, None)
    await engine.dispose()


@pytest.fixture
async def client(session_factory: async_sessionmaker[AsyncSession]) -> AsyncGenerator[AsyncClient]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


async def test_upload_recording_returns_202_with_uploaded_status(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/recordings", files={"file": ("meeting.mp3", b"audio-bytes", "audio/mpeg")}
    )

    assert response.status_code == 202
    body = response.json()
    assert body["filename"] == "meeting.mp3"
    assert body["status"] == "UPLOADED"
    assert body["transcript_text"] is None
    assert body["keywords"] is None


async def test_list_recordings_returns_all_recordings_newest_first(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession]
) -> None:
    async with session_factory() as session:
        session.add_all(
            [
                Recording(
                    id=uuid.uuid4(),
                    filename="older.mp3",
                    storage_path="/data/recordings/older.mp3",
                    status=RecordingStatus.COMPLETED,
                    created_at=datetime(2024, 1, 1, tzinfo=UTC),
                ),
                Recording(
                    id=uuid.uuid4(),
                    filename="newer.mp3",
                    storage_path="/data/recordings/newer.mp3",
                    status=RecordingStatus.TRANSCRIBING,
                    created_at=datetime(2024, 1, 2, tzinfo=UTC),
                ),
            ]
        )
        await session.commit()

    response = await client.get("/api/v1/recordings")

    assert response.status_code == 200
    body = response.json()
    assert [item["filename"] for item in body] == ["newer.mp3", "older.mp3"]


async def test_list_recordings_filters_by_in_progress_tab(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession]
) -> None:
    async with session_factory() as session:
        session.add_all(
            [
                Recording(
                    id=uuid.uuid4(),
                    filename="done.mp3",
                    storage_path="/data/recordings/done.mp3",
                    status=RecordingStatus.COMPLETED,
                ),
                Recording(
                    id=uuid.uuid4(),
                    filename="failed.mp3",
                    storage_path="/data/recordings/failed.mp3",
                    status=RecordingStatus.FAILED,
                ),
                Recording(
                    id=uuid.uuid4(),
                    filename="in-progress.mp3",
                    storage_path="/data/recordings/in-progress.mp3",
                    status=RecordingStatus.SUMMARIZING,
                ),
            ]
        )
        await session.commit()

    response = await client.get("/api/v1/recordings", params={"tab": "in_progress"})

    assert response.status_code == 200
    body = response.json()
    assert [item["filename"] for item in body] == ["in-progress.mp3"]


async def test_list_recordings_filters_by_done_tab(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession]
) -> None:
    async with session_factory() as session:
        session.add_all(
            [
                Recording(
                    id=uuid.uuid4(),
                    filename="done.mp3",
                    storage_path="/data/recordings/done.mp3",
                    status=RecordingStatus.COMPLETED,
                ),
                Recording(
                    id=uuid.uuid4(),
                    filename="failed.mp3",
                    storage_path="/data/recordings/failed.mp3",
                    status=RecordingStatus.FAILED,
                ),
                Recording(
                    id=uuid.uuid4(),
                    filename="in-progress.mp3",
                    storage_path="/data/recordings/in-progress.mp3",
                    status=RecordingStatus.SUMMARIZING,
                ),
            ]
        )
        await session.commit()

    response = await client.get("/api/v1/recordings", params={"tab": "done"})

    assert response.status_code == 200
    body = response.json()
    assert {item["filename"] for item in body} == {"done.mp3", "failed.mp3"}


async def test_list_recordings_filters_by_search_query_case_insensitively(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession]
) -> None:
    async with session_factory() as session:
        session.add_all(
            [
                Recording(
                    id=uuid.uuid4(),
                    filename="Team Meeting.mp3",
                    storage_path="/data/recordings/team-meeting.mp3",
                    status=RecordingStatus.COMPLETED,
                ),
                Recording(
                    id=uuid.uuid4(),
                    filename="standup.mp3",
                    storage_path="/data/recordings/standup.mp3",
                    status=RecordingStatus.COMPLETED,
                ),
            ]
        )
        await session.commit()

    response = await client.get("/api/v1/recordings", params={"q": "meeting"})

    assert response.status_code == 200
    body = response.json()
    assert [item["filename"] for item in body] == ["Team Meeting.mp3"]


async def test_get_recording_returns_404_when_missing(client: AsyncClient) -> None:
    response = await client.get(f"/api/v1/recordings/{uuid.uuid4()}")

    assert response.status_code == 404


async def test_get_recording_exposes_nlp_fields_once_completed(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession]
) -> None:
    recording_id = uuid.uuid4()
    async with session_factory() as session:
        session.add(
            Recording(
                id=recording_id,
                filename="meeting.mp3",
                storage_path="/data/recordings/meeting.mp3",
                status=RecordingStatus.COMPLETED,
                language="en",
                transcript_text="Hello there.",
                summary_text="Hello there.",
                keywords=["hello"],
                title="Hello there",
                description="Hello there.",
                chapters=[{"title": "Hello there", "text": "Hello there."}],
            )
        )
        await session.commit()

    response = await client.get(f"/api/v1/recordings/{recording_id}")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "COMPLETED"
    assert body["language"] == "en"
    assert body["transcript_text"] == "Hello there."
    assert body["summary_text"] == "Hello there."
    assert body["keywords"] == ["hello"]
    assert body["title"] == "Hello there"
    assert body["chapters"] == [{"title": "Hello there", "text": "Hello there."}]
    assert "srt_path" not in body


async def test_get_recording_status_returns_404_when_missing(client: AsyncClient) -> None:
    response = await client.get(f"/api/v1/recordings/{uuid.uuid4()}/status")

    assert response.status_code == 404


async def test_get_recording_status_returns_lightweight_payload(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession]
) -> None:
    recording_id = uuid.uuid4()
    async with session_factory() as session:
        session.add(
            Recording(
                id=recording_id,
                filename="meeting.mp3",
                storage_path="/data/recordings/meeting.mp3",
                status=RecordingStatus.TRANSCRIBING,
            )
        )
        await session.commit()

    response = await client.get(f"/api/v1/recordings/{recording_id}/status")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(recording_id)
    assert body["status"] == "TRANSCRIBING"
    assert body["error_message"] is None
    assert "transcript_text" not in body
    assert "keywords" not in body


async def test_get_recording_status_exposes_error_message_when_failed(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession]
) -> None:
    recording_id = uuid.uuid4()
    async with session_factory() as session:
        session.add(
            Recording(
                id=recording_id,
                filename="meeting.mp3",
                storage_path="/data/recordings/meeting.mp3",
                status=RecordingStatus.FAILED,
                error_message="ffmpeg exited with code 1",
            )
        )
        await session.commit()

    response = await client.get(f"/api/v1/recordings/{recording_id}/status")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "FAILED"
    assert body["error_message"] == "ffmpeg exited with code 1"


async def test_get_recording_srt_returns_404_when_not_ready(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession]
) -> None:
    recording_id = uuid.uuid4()
    async with session_factory() as session:
        session.add(
            Recording(
                id=recording_id,
                filename="meeting.mp3",
                storage_path="/data/recordings/meeting.mp3",
                status=RecordingStatus.TRANSCRIBING,
            )
        )
        await session.commit()

    response = await client.get(f"/api/v1/recordings/{recording_id}/srt")

    assert response.status_code == 404


async def test_get_recording_srt_returns_file_contents_when_ready(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession]
) -> None:
    recording_id = uuid.uuid4()
    srt_path = recording_dir(recording_id) / "transcript.srt"
    srt_path.parent.mkdir(parents=True, exist_ok=True)
    srt_content = "1\n00:00:00,000 --> 00:00:01,000\nHello there.\n\n"
    srt_path.write_bytes(srt_content.encode("utf-8"))

    async with session_factory() as session:
        session.add(
            Recording(
                id=recording_id,
                filename="meeting.mp3",
                storage_path="/data/recordings/meeting.mp3",
                status=RecordingStatus.COMPLETED,
                srt_path=str(srt_path),
            )
        )
        await session.commit()

    response = await client.get(f"/api/v1/recordings/{recording_id}/srt")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/x-subrip"
    assert response.text == srt_content


async def test_get_recording_srt_returns_404_when_recording_missing(client: AsyncClient) -> None:
    response = await client.get(f"/api/v1/recordings/{uuid.uuid4()}/srt")

    assert response.status_code == 404


async def test_delete_recording_returns_404_when_missing(client: AsyncClient) -> None:
    response = await client.delete(f"/api/v1/recordings/{uuid.uuid4()}")

    assert response.status_code == 404


async def test_delete_recording_removes_it_and_its_files(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession]
) -> None:
    recording_id = uuid.uuid4()
    srt_path = recording_dir(recording_id) / "transcript.srt"
    srt_path.parent.mkdir(parents=True, exist_ok=True)
    srt_path.write_bytes(b"1\n00:00:00,000 --> 00:00:01,000\nHello there.\n\n")

    async with session_factory() as session:
        session.add(
            Recording(
                id=recording_id,
                filename="meeting.mp3",
                storage_path=str(srt_path.parent / "meeting.mp3"),
                status=RecordingStatus.COMPLETED,
                srt_path=str(srt_path),
            )
        )
        await session.commit()

    response = await client.delete(f"/api/v1/recordings/{recording_id}")

    assert response.status_code == 204
    assert not srt_path.parent.exists()

    follow_up = await client.get(f"/api/v1/recordings/{recording_id}")
    assert follow_up.status_code == 404
