from app.core.config import get_settings
from app.services.nlp.models import get_keyword_model


def extract_keywords(text: str) -> list[str]:
    settings = get_settings()
    pairs = get_keyword_model().extract_keywords(
        text, keyphrase_ngram_range=(1, 2), top_n=settings.KEYWORDS_COUNT
    )
    return [keyword for keyword, _score in pairs]


def merge_keywords(keyword_lists: list[list[str]]) -> list[str]:
    settings = get_settings()
    merged: list[str] = []
    seen: set[str] = set()
    for keywords in keyword_lists:
        for keyword in keywords:
            if keyword not in seen:
                seen.add(keyword)
                merged.append(keyword)

    return merged[: settings.KEYWORDS_COUNT]
