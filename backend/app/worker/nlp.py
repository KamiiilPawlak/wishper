from functools import lru_cache

import nltk
from keybert import KeyBERT
from sentence_transformers import SentenceTransformer
from sumy.nlp.tokenizers import Tokenizer
from sumy.parsers.plaintext import PlaintextParser
from sumy.summarizers.text_rank import TextRankSummarizer

from app.core.config import get_settings

_SUMY_LANGUAGES = {"pl": "polish", "en": "english"}
_DEFAULT_SUMY_LANGUAGE = "english"
_TITLE_MAX_LENGTH = 80


def _ensure_nltk_data() -> None:
    for package in ("punkt", "punkt_tab"):
        try:
            nltk.data.find(f"tokenizers/{package}")
        except LookupError:
            nltk.download(package, quiet=True)


@lru_cache
def _get_embedding_model() -> SentenceTransformer:
    return SentenceTransformer(get_settings().EMBEDDING_MODEL_NAME)


@lru_cache
def _get_keyword_model() -> KeyBERT:
    return KeyBERT(model=_get_embedding_model())


def _target_sentence_count(total_sentences: int) -> int:
    settings = get_settings()
    target = min(settings.SUMMARY_MAX_SENTENCES, total_sentences // 4, total_sentences)
    return max(settings.SUMMARY_MIN_SENTENCES, target)


def summarize(text: str, language: str | None = None) -> str:
    _ensure_nltk_data()
    sumy_language = _SUMY_LANGUAGES.get(language or "", _DEFAULT_SUMY_LANGUAGE)
    parser = PlaintextParser.from_string(text, Tokenizer(sumy_language))
    total_sentences = len(parser.document.sentences)
    if total_sentences == 0:
        return ""

    sentence_count = _target_sentence_count(total_sentences)
    summarizer = TextRankSummarizer()
    sentences = summarizer(parser.document, sentence_count)
    return " ".join(str(sentence) for sentence in sentences)


def extract_keywords(text: str) -> list[str]:
    settings = get_settings()
    pairs = _get_keyword_model().extract_keywords(
        text, keyphrase_ngram_range=(1, 2), top_n=settings.KEYWORDS_COUNT
    )
    return [keyword for keyword, _score in pairs]


def generate_title_and_description(summary: str, keywords: list[str]) -> tuple[str, str]:
    first_sentence = next((s.strip() for s in summary.split(". ") if s.strip()), "")
    if not first_sentence:
        title = ", ".join(keywords[:3]) or "Untitled recording"
        return title, summary

    first_sentence = first_sentence.rstrip(".")
    if len(first_sentence) > _TITLE_MAX_LENGTH:
        first_sentence = first_sentence[: _TITLE_MAX_LENGTH - 3].rstrip() + "..."

    return first_sentence, summary
