import pytest

from app.worker.nlp import extract_keywords, generate_title_and_description, summarize

_SAMPLE_TRANSCRIPT = """
The team discussed the quarterly roadmap for the recording platform.
The main priority is finishing the transcription pipeline before moving
on to the natural language processing features. Several attendees raised
concerns about model loading times and suggested caching the models on
disk between worker restarts. The group agreed to revisit storage costs
once the summarization and keyword extraction steps are in place. Finally,
the meeting closed with an action item to document the plan before
starting implementation.
""".strip()


def test_generate_title_and_description_uses_first_sentence_as_title() -> None:
    summary = "This is the first sentence. This is the second sentence."

    title, description = generate_title_and_description(summary, ["one", "two"])

    assert title == "This is the first sentence"
    assert description == summary


def test_generate_title_and_description_truncates_long_first_sentence() -> None:
    long_sentence = "word " * 30
    summary = f"{long_sentence.strip()}. Second sentence."

    title, _description = generate_title_and_description(summary, [])

    assert len(title) <= 80
    assert title.endswith("...")


def test_generate_title_and_description_falls_back_to_keywords_when_summary_empty() -> None:
    title, description = generate_title_and_description("", ["alpha", "beta", "gamma", "delta"])

    assert title == "alpha, beta, gamma"
    assert description == ""


def test_generate_title_and_description_falls_back_to_default_when_nothing_available() -> None:
    title, description = generate_title_and_description("", [])

    assert title == "Untitled recording"
    assert description == ""


@pytest.mark.slow
def test_nlp_pipeline_produces_sensible_summary_and_keywords_end_to_end() -> None:
    summary = summarize(_SAMPLE_TRANSCRIPT, "en")
    keywords = extract_keywords(_SAMPLE_TRANSCRIPT)
    title, description = generate_title_and_description(summary, keywords)

    assert summary
    assert summary != _SAMPLE_TRANSCRIPT
    assert len(summary) < len(_SAMPLE_TRANSCRIPT)

    assert keywords
    assert all(isinstance(keyword, str) and keyword for keyword in keywords)

    assert title
    assert description == summary
