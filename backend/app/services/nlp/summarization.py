from sumy.nlp.tokenizers import Tokenizer
from sumy.parsers.plaintext import PlaintextParser
from sumy.summarizers.text_rank import TextRankSummarizer

from app.core.config import get_settings
from app.services.nlp.language import ensure_nltk_data, resolve_sumy_language


def _target_sentence_count(total_sentences: int) -> int:
    settings = get_settings()
    target = min(settings.SUMMARY_MAX_SENTENCES, total_sentences // 4, total_sentences)
    return max(settings.SUMMARY_MIN_SENTENCES, target)


def summarize(text: str, language: str | None = None) -> str:
    ensure_nltk_data()
    parser = PlaintextParser.from_string(text, Tokenizer(resolve_sumy_language(language)))
    total_sentences = len(parser.document.sentences)
    if total_sentences == 0:
        return ""

    sentence_count = _target_sentence_count(total_sentences)
    summarizer = TextRankSummarizer()
    sentences = summarizer(parser.document, sentence_count)
    return " ".join(str(sentence) for sentence in sentences)


def merge_summaries(summaries: list[str], language: str | None = None) -> str:
    non_empty = [summary for summary in summaries if summary.strip()]
    if len(non_empty) <= 1:
        return non_empty[0] if non_empty else ""

    return summarize(" ".join(non_empty), language)
