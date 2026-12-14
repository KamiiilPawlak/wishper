import subprocess
import uuid

from app.db.sync_session import get_sync_session
from app.models.recording import Recording, RecordingStatus
from app.storage.local import recording_dir
from app.worker.celery_app import celery_app
from app.worker.nlp import (
    chunk_text,
    detect_chapters,
    extract_keywords,
    generate_title_and_description,
    merge_keywords,
    merge_summaries,
    summarize,
)
from app.worker.transcription import transcribe, write_srt


def _convert_to_wav(input_path: str, output_path: str) -> None:
    subprocess.run(
        ["ffmpeg", "-y", "-i", input_path, "-ar", "16000", "-ac", "1", "-f", "wav", output_path],
        capture_output=True,
        text=True,
        check=True,
    )


@celery_app.task(name="process_recording")  # type: ignore[untyped-decorator]
def process_recording(recording_id: str) -> None:
    with get_sync_session() as session:
        recording = session.get(Recording, uuid.UUID(recording_id))
        if recording is None:
            return

        recording.status = RecordingStatus.CONVERTING
        session.commit()

        converted_path = recording_dir(recording.id) / "converted.wav"

        try:
            _convert_to_wav(recording.storage_path, str(converted_path))
        except subprocess.CalledProcessError as exc:
            recording.status = RecordingStatus.FAILED
            recording.error_message = exc.stderr
            session.commit()
            return

        recording.status = RecordingStatus.TRANSCRIBING
        session.commit()

        try:
            result = transcribe(str(converted_path))
        except Exception as exc:
            recording.status = RecordingStatus.FAILED
            recording.error_message = str(exc)
            session.commit()
            return

        srt_path = recording_dir(recording.id) / "transcript.srt"
        write_srt(result.segments, str(srt_path))

        recording.language = result.language
        recording.transcript_text = result.text
        recording.srt_path = str(srt_path)
        recording.status = RecordingStatus.TRANSCRIBED
        session.commit()

        try:
            chunks = chunk_text(recording.transcript_text, recording.language)

            if len(chunks) > 1:
                recording.status = RecordingStatus.CHUNKING
                session.commit()

            recording.status = RecordingStatus.SUMMARIZING
            session.commit()

            summaries = [summarize(chunk, recording.language) for chunk in chunks]
            keyword_lists = [extract_keywords(chunk) for chunk in chunks]
            summary = merge_summaries(summaries, recording.language)
            keywords = merge_keywords(keyword_lists)
            title, description = generate_title_and_description(summary, keywords)
            chapters = detect_chapters(recording.transcript_text, recording.language)
        except Exception as exc:
            recording.status = RecordingStatus.FAILED
            recording.error_message = str(exc)
            session.commit()
            return

        recording.summary_text = summary
        recording.keywords = keywords
        recording.title = title
        recording.description = description
        recording.chapters = chapters
        recording.status = RecordingStatus.COMPLETED
        session.commit()
