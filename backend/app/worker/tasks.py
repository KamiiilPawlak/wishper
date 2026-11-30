import subprocess
import uuid

from app.db.sync_session import get_sync_session
from app.models.recording import Recording, RecordingStatus
from app.storage.local import recording_dir
from app.worker.celery_app import celery_app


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

        output_path = recording_dir(recording.id) / "converted.wav"

        try:
            _convert_to_wav(recording.storage_path, str(output_path))
        except subprocess.CalledProcessError as exc:
            recording.status = RecordingStatus.FAILED
            recording.error_message = exc.stderr
            session.commit()
            return

        recording.status = RecordingStatus.TRANSCRIBING
        session.commit()
