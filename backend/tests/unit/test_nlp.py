import pytest
from sentence_transformers import util as st_util

from app.core.config import get_settings
from app.services.nlp import chapters as chapters_module
from app.services.nlp import (
    chunk_text,
    detect_chapters,
    extract_keywords,
    generate_title_and_description,
    merge_keywords,
    merge_summaries,
    summarize,
)
from app.services.nlp import chunking as chunking_module
from app.services.nlp import summarization as summarization_module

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


def test_chunk_text_returns_single_chunk_when_under_threshold(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        chunking_module,
        "sent_tokenize",
        lambda text, language: ["One two three.", "Four five six."],
    )

    chunks = chunk_text("One two three. Four five six.", "en")

    assert chunks == ["One two three. Four five six."]


def test_chunk_text_returns_input_unchanged_when_blank() -> None:
    assert chunk_text("   ") == ["   "]


def test_chunk_text_splits_at_word_threshold(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CHUNK_DURATION_MINUTES", "1")
    get_settings.cache_clear()
    try:
        first_sentence = " ".join(["word"] * 150) + "."
        second_sentence = "last."
        monkeypatch.setattr(
            chunking_module,
            "sent_tokenize",
            lambda text, language: [first_sentence, second_sentence],
        )

        chunks = chunk_text("ignored", "en")

        assert chunks == [first_sentence, second_sentence]
    finally:
        get_settings.cache_clear()


def test_chunk_text_splits_long_text_into_multiple_chunks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CHUNK_DURATION_MINUTES", "1")
    get_settings.cache_clear()
    try:
        sentences = [f"Sentence{i} " + "word " * 40 + "end." for i in range(10)]
        monkeypatch.setattr(chunking_module, "sent_tokenize", lambda text, language: sentences)

        chunks = chunk_text("ignored", "en")

        assert len(chunks) > 1
        assert sum(chunk.count(f"Sentence{i}") for i in range(10) for chunk in chunks) == 10
    finally:
        get_settings.cache_clear()


def test_merge_summaries_returns_single_summary_unchanged() -> None:
    assert merge_summaries(["Only summary."]) == "Only summary."


def test_merge_summaries_returns_empty_string_when_nothing_to_merge() -> None:
    assert merge_summaries([]) == ""
    assert merge_summaries(["", "   "]) == ""


def test_merge_summaries_resummarizes_combined_text_when_multiple(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        summarization_module, "summarize", lambda text, language=None: f"combined:{text}"
    )

    result = merge_summaries(["First part.", "Second part."], "en")

    assert result == "combined:First part. Second part."


def test_merge_keywords_dedupes_preserving_order() -> None:
    keywords = merge_keywords([["alpha", "beta"], ["beta", "gamma"], ["delta"]])

    assert keywords == ["alpha", "beta", "gamma", "delta"]


def test_merge_keywords_caps_at_keywords_count(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("KEYWORDS_COUNT", "2")
    get_settings.cache_clear()
    try:
        keywords = merge_keywords([["alpha", "beta", "gamma"]])

        assert keywords == ["alpha", "beta"]
    finally:
        get_settings.cache_clear()


class _FakeEmbeddingModel:
    def encode(self, sentences: list[str]) -> list[str]:
        return sentences


def test_detect_chapters_returns_empty_list_for_blank_text() -> None:
    assert detect_chapters("   ") == []


def test_detect_chapters_returns_single_chapter_for_single_sentence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(chapters_module, "sent_tokenize", lambda text, language: ["Only sentence."])

    chapters = detect_chapters("Only sentence.", "en")

    assert chapters == [{"title": "Only sentence", "text": "Only sentence."}]


def test_detect_chapters_splits_on_similarity_drop(monkeypatch: pytest.MonkeyPatch) -> None:
    sentences = [
        "Topic one begins.",
        "Still topic one.",
        "Totally different topic now.",
        "More of topic two.",
    ]
    monkeypatch.setattr(chapters_module, "sent_tokenize", lambda text, language: sentences)
    monkeypatch.setattr(chapters_module, "get_embedding_model", lambda: _FakeEmbeddingModel())

    similarities = iter([0.9, 0.1, 0.9])
    monkeypatch.setattr(st_util, "cos_sim", lambda a, b: next(similarities))

    chapters = detect_chapters("ignored", "en")

    assert [chapter["text"] for chapter in chapters] == [
        "Topic one begins. Still topic one.",
        "Totally different topic now. More of topic two.",
    ]
    assert [chapter["title"] for chapter in chapters] == [
        "Topic one begins",
        "Totally different topic now",
    ]


def test_detect_chapters_respects_custom_similarity_threshold(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CHAPTER_SIMILARITY_THRESHOLD", "0.8")
    get_settings.cache_clear()
    try:
        sentences = ["First.", "Second."]
        monkeypatch.setattr(chapters_module, "sent_tokenize", lambda text, language: sentences)
        monkeypatch.setattr(chapters_module, "get_embedding_model", lambda: _FakeEmbeddingModel())
        monkeypatch.setattr(st_util, "cos_sim", lambda a, b: 0.7)

        chapters = detect_chapters("ignored", "en")

        assert len(chapters) == 2
    finally:
        get_settings.cache_clear()


@pytest.mark.slow
def test_nlp_pipeline_produces_sensible_summary_and_keywords_end_to_end() -> None:
    summary = summarize(_SAMPLE_TRANSCRIPT, "en")
    keywords = extract_keywords(_SAMPLE_TRANSCRIPT)
    title, description = generate_title_and_description(summary, keywords)
    chapters = detect_chapters(_SAMPLE_TRANSCRIPT, "en")

    assert summary
    assert summary != _SAMPLE_TRANSCRIPT
    assert len(summary) < len(_SAMPLE_TRANSCRIPT)

    assert keywords
    assert all(isinstance(keyword, str) and keyword for keyword in keywords)

    assert title
    assert description == summary

    assert chapters
    assert all(chapter["title"] and chapter["text"] for chapter in chapters)
