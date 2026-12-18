import nltk

_SUMY_LANGUAGES = {"pl": "polish", "en": "english"}
_DEFAULT_SUMY_LANGUAGE = "english"


def ensure_nltk_data() -> None:
    for package in ("punkt", "punkt_tab"):
        try:
            nltk.data.find(f"tokenizers/{package}")
        except LookupError:
            nltk.download(package, quiet=True)


def resolve_sumy_language(language: str | None) -> str:
    return _SUMY_LANGUAGES.get(language or "", _DEFAULT_SUMY_LANGUAGE)
