from nltk.tokenize import sent_tokenize
from sentence_transformers import util

from app.core.config import get_settings
from app.services.nlp.language import ensure_nltk_data, resolve_sumy_language
from app.services.nlp.models import get_embedding_model
from app.services.nlp.text_utils import first_sentence, truncate_title


def detect_chapters(text: str, language: str | None = None) -> list[dict[str, object]]:
    if not text.strip():
        return []

    ensure_nltk_data()
    sentences = sent_tokenize(text, language=resolve_sumy_language(language))
    if len(sentences) <= 1:
        return [_build_chapter(sentences[0] if sentences else text)]

    settings = get_settings()
    embeddings = get_embedding_model().encode(sentences)

    groups: list[list[str]] = [[sentences[0]]]
    for index in range(1, len(sentences)):
        similarity = float(util.cos_sim(embeddings[index - 1], embeddings[index]))
        if similarity < settings.CHAPTER_SIMILARITY_THRESHOLD:
            groups.append([])
        groups[-1].append(sentences[index])

    return [_build_chapter(" ".join(group)) for group in groups]


def _build_chapter(text: str) -> dict[str, object]:
    sentence = first_sentence(text)
    title = truncate_title(sentence) if sentence else "Untitled chapter"
    return {"title": title, "text": text}
