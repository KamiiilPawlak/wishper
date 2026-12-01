import subprocess
import uuid
import wave
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import get_settings
from app.db.base import Base
from app.models.recording import Recording, RecordingStatus
from app.storage.local import recording_dir, save_file
from app.worker import tasks
from app.worker.tasks import process_recording


@pytest.fixture(autouse=True)
def _storage_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[None]:
    get_settings.cache_clear()
    monkeypatch.setenv("STORAGE_PATH", str(tmp_path))
    yield
    get_settings.cache_clear()


@pytest.fixture
def sync_session_factory(monkeypatch: pytest.MonkeyPatch) -> Generator[sessionmaker[Session]]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(engine, expire_on_commit=False)

    @contextmanager
    def _get_sync_session() -> Generator[Session]:
        with session_factory() as session:
            yield session

    monkeypatch.setattr(tasks, "get_sync_session", _get_sync_session)

    yield session_factory

    engine.dispose()


@pytest.fixture
def valid_audio_bytes(tmp_path: Path) -> bytes:
    audio_path = tmp_path / "source.mp3"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=0.5", str(audio_path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return audio_path.read_bytes()


def test_process_recording_converts_audio_and_marks_transcribing(
    sync_session_factory: sessionmaker[Session], valid_audio_bytes: bytes
) -> None:
    recording_id = uuid.uuid4()
    storage_path = save_file(recording_id, "meeting.mp3", valid_audio_bytes)
    with sync_session_factory() as session:
        session.add(
            Recording(
                id=recording_id,
                filename="meeting.mp3",
                storage_path=storage_path,
                status=RecordingStatus.UPLOADED,
            )
        )
        session.commit()

    process_recording(str(recording_id))

    with sync_session_factory() as session:
        updated = session.get(Recording, recording_id)
        assert updated is not None
        assert updated.status == RecordingStatus.TRANSCRIBING
        assert updated.error_message is None

    output_path = recording_dir(recording_id) / "converted.wav"
    assert output_path.exists()

    with wave.open(str(output_path), "rb") as wav_file:
        assert wav_file.getframerate() == 16000
        assert wav_file.getnchannels() == 1


def test_process_recording_marks_failed_on_ffmpeg_error(
    sync_session_factory: sessionmaker[Session],
) -> None:
    recording_id = uuid.uuid4()
    storage_path = save_file(recording_id, "broken.mp3", b"not an audio file")
    with sync_session_factory() as session:
        session.add(
            Recording(
                id=recording_id,
                filename="broken.mp3",
                storage_path=storage_path,
                status=RecordingStatus.UPLOADED,
            )
        )
        session.commit()

    process_recording(str(recording_id))

    with sync_session_factory() as session:
        updated = session.get(Recording, recording_id)
        assert updated is not None
        assert updated.status == RecordingStatus.FAILED
        assert updated.error_message
