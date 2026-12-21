from collections.abc import Iterable
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from faster_whisper import WhisperModel

from app.core.config import get_settings


@dataclass(frozen=True)
class TranscriptSegment:
    start: float
    end: float
    text: str


@dataclass(frozen=True)
class TranscriptionResult:
    language: str
    segments: list[TranscriptSegment]
    text: str
    duration: float | None = None


@lru_cache
def _get_model() -> WhisperModel:
    settings = get_settings()
    return WhisperModel(settings.WHISPER_MODEL_SIZE, compute_type=settings.WHISPER_COMPUTE_TYPE)


def transcribe(audio_path: str) -> TranscriptionResult:
    segments_iter, info = _get_model().transcribe(audio_path)
    segments = [
        TranscriptSegment(start=segment.start, end=segment.end, text=segment.text.strip())
        for segment in segments_iter
    ]
    text = " ".join(segment.text for segment in segments).strip()

    return TranscriptionResult(
        language=info.language, segments=segments, text=text, duration=info.duration
    )


def _format_timestamp(seconds: float) -> str:
    total_ms = round(seconds * 1000)
    hours, remainder_ms = divmod(total_ms, 3_600_000)
    minutes, remainder_ms = divmod(remainder_ms, 60_000)
    secs, milliseconds = divmod(remainder_ms, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def write_srt(segments: Iterable[TranscriptSegment], output_path: str) -> None:
    blocks = []
    for index, segment in enumerate(segments, start=1):
        timing = f"{_format_timestamp(segment.start)} --> {_format_timestamp(segment.end)}"
        blocks.append(f"{index}\n{timing}\n{segment.text}\n")

    Path(output_path).write_text("\n".join(blocks), encoding="utf-8")
