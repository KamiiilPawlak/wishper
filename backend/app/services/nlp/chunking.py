from nltk.tokenize import sent_tokenize

from app.core.config import get_settings
from app.services.nlp.language import ensure_nltk_data, resolve_sumy_language

_WORDS_PER_MINUTE = 150


def chunk_text(text: str, language: str | None = None) -> list[str]:
    if not text.strip():
        return [text]

    ensure_nltk_data()
    sentences = sent_tokenize(text, language=resolve_sumy_language(language))
    if not sentences:
        return [text]

    chunk_size_words = get_settings().CHUNK_DURATION_MINUTES * _WORDS_PER_MINUTE

    chunks: list[str] = []
    current: list[str] = []
    current_word_count = 0
    for sentence in sentences:
        sentence_word_count = len(sentence.split())
        if current and current_word_count + sentence_word_count > chunk_size_words:
            chunks.append(" ".join(current))
            current = []
            current_word_count = 0
        current.append(sentence)
        current_word_count += sentence_word_count

    if current:
        chunks.append(" ".join(current))

    return chunks
