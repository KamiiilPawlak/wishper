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
from app.services.transcription import TranscriptionResult, TranscriptSegment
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


def _mock_nlp(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tasks, "chunk_text", lambda text, language: [text])
    monkeypatch.setattr(tasks, "summarize", lambda text, language: "Summary of the recording.")
    monkeypatch.setattr(tasks, "extract_keywords", lambda text: ["meeting", "summary"])
    monkeypatch.setattr(tasks, "merge_summaries", lambda summaries, language: summaries[0])
    monkeypatch.setattr(tasks, "merge_keywords", lambda keyword_lists: keyword_lists[0])
    monkeypatch.setattr(
        tasks,
        "generate_title_and_description",
        lambda summary, keywords: ("Summary of the recording", summary),
    )
    monkeypatch.setattr(
        tasks,
        "detect_chapters",
        lambda text, language: [{"title": "Chapter one", "text": text}],
    )


def test_process_recording_converts_transcribes_and_summarizes_audio(
    sync_session_factory: sessionmaker[Session],
    valid_audio_bytes: bytes,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    transcription_result = TranscriptionResult(
        language="pl",
        segments=[TranscriptSegment(start=0.0, end=0.5, text="Cześć.")],
        text="Cześć.",
        duration=0.5,
    )
    monkeypatch.setattr(tasks, "transcribe", lambda audio_path: transcription_result)
    _mock_nlp(monkeypatch)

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
        assert updated.status == RecordingStatus.COMPLETED
        assert updated.error_message is None
        assert updated.language == "pl"
        assert updated.duration_seconds == 0.5
        assert updated.transcript_text == "Cześć."
        assert updated.srt_path == str(recording_dir(recording_id) / "transcript.srt")
        assert updated.summary_text == "Summary of the recording."
        assert updated.keywords == ["meeting", "summary"]
        assert updated.title == "Summary of the recording"
        assert updated.description == "Summary of the recording."
        assert updated.chapters == [{"title": "Chapter one", "text": "Cześć."}]

    converted_path = recording_dir(recording_id) / "converted.wav"
    assert converted_path.exists()

    with wave.open(str(converted_path), "rb") as wav_file:
        assert wav_file.getframerate() == 16000
        assert wav_file.getnchannels() == 1

    srt_path = recording_dir(recording_id) / "transcript.srt"
    assert "Cześć." in srt_path.read_text(encoding="utf-8")


def test_process_recording_chunks_long_transcripts_and_merges_results(
    sync_session_factory: sessionmaker[Session],
    valid_audio_bytes: bytes,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    transcription_result = TranscriptionResult(
        language="en",
        segments=[TranscriptSegment(start=0.0, end=0.5, text="Long recording.")],
        text="Long recording.",
    )
    monkeypatch.setattr(tasks, "transcribe", lambda audio_path: transcription_result)
    monkeypatch.setattr(tasks, "chunk_text", lambda text, language: ["chunk one", "chunk two"])
    monkeypatch.setattr(tasks, "summarize", lambda text, language: f"summary of {text}")
    monkeypatch.setattr(tasks, "extract_keywords", lambda text: [f"keyword-{text}"])
    monkeypatch.setattr(tasks, "merge_summaries", lambda summaries, language: " | ".join(summaries))
    monkeypatch.setattr(
        tasks, "merge_keywords", lambda keyword_lists: [kw for kws in keyword_lists for kw in kws]
    )
    monkeypatch.setattr(
        tasks,
        "generate_title_and_description",
        lambda summary, keywords: ("Long recording title", summary),
    )
    monkeypatch.setattr(tasks, "detect_chapters", lambda text, language: [])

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
        assert updated.status == RecordingStatus.COMPLETED
        assert updated.error_message is None
        assert updated.summary_text == "summary of chunk one | summary of chunk two"
        assert updated.keywords == ["keyword-chunk one", "keyword-chunk two"]
        assert updated.title == "Long recording title"


def test_process_recording_marks_failed_on_nlp_error(
    sync_session_factory: sessionmaker[Session],
    valid_audio_bytes: bytes,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    transcription_result = TranscriptionResult(
        language="pl",
        segments=[TranscriptSegment(start=0.0, end=0.5, text="Cześć.")],
        text="Cześć.",
    )
    monkeypatch.setattr(tasks, "transcribe", lambda audio_path: transcription_result)

    def _raise(text: str, language: str | None) -> str:
        raise RuntimeError("summarization failed")

    monkeypatch.setattr(tasks, "chunk_text", lambda text, language: [text])
    monkeypatch.setattr(tasks, "summarize", _raise)
    monkeypatch.setattr(tasks, "extract_keywords", lambda text: ["meeting"])
    monkeypatch.setattr(tasks, "merge_summaries", lambda summaries, language: summaries[0])
    monkeypatch.setattr(tasks, "merge_keywords", lambda keyword_lists: keyword_lists[0])
    monkeypatch.setattr(
        tasks,
        "generate_title_and_description",
        lambda summary, keywords: ("Title", "Description"),
    )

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
        assert updated.status == RecordingStatus.FAILED
        assert updated.error_message == "summarization failed"
        assert updated.transcript_text == "Cześć."


def test_process_recording_marks_failed_on_transcription_error(
    sync_session_factory: sessionmaker[Session],
    valid_audio_bytes: bytes,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def _raise(audio_path: str) -> TranscriptionResult:
        raise RuntimeError("model failed to load")

    monkeypatch.setattr(tasks, "transcribe", _raise)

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
        assert updated.status == RecordingStatus.FAILED
        assert updated.error_message == "model failed to load"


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
