_TITLE_MAX_LENGTH = 80


def first_sentence(text: str) -> str:
    return next((s.strip() for s in text.split(". ") if s.strip()), "")


def truncate_title(sentence: str) -> str:
    sentence = sentence.rstrip(".")
    if len(sentence) > _TITLE_MAX_LENGTH:
        sentence = sentence[: _TITLE_MAX_LENGTH - 3].rstrip() + "..."
    return sentence
