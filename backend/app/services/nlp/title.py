from app.services.nlp.text_utils import first_sentence, truncate_title


def generate_title_and_description(summary: str, keywords: list[str]) -> tuple[str, str]:
    sentence = first_sentence(summary)
    if not sentence:
        title = ", ".join(keywords[:3]) or "Untitled recording"
        return title, summary

    return truncate_title(sentence), summary
