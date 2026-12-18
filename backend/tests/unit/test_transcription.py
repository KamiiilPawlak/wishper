from pathlib import Path

from app.services.transcription import TranscriptSegment, write_srt


def test_write_srt_formats_segments_with_timestamps_and_index(tmp_path: Path) -> None:
    segments = [
        TranscriptSegment(start=0.0, end=1.5, text="Hello there."),
        TranscriptSegment(start=1.5, end=63.25, text="Second line."),
    ]
    output_path = tmp_path / "transcript.srt"

    write_srt(segments, str(output_path))

    assert output_path.read_text(encoding="utf-8") == (
        "1\n"
        "00:00:00,000 --> 00:00:01,500\n"
        "Hello there.\n"
        "\n"
        "2\n"
        "00:00:01,500 --> 00:01:03,250\n"
        "Second line.\n"
    )


def test_write_srt_handles_no_segments(tmp_path: Path) -> None:
    output_path = tmp_path / "transcript.srt"

    write_srt([], str(output_path))

    assert output_path.read_text(encoding="utf-8") == ""
