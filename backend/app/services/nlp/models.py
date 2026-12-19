from functools import lru_cache

from keybert import KeyBERT
from sentence_transformers import SentenceTransformer

from app.core.config import get_settings


@lru_cache
def get_embedding_model() -> SentenceTransformer:
    return SentenceTransformer(get_settings().EMBEDDING_MODEL_NAME)


@lru_cache
def get_keyword_model() -> KeyBERT:
    return KeyBERT(model=get_embedding_model())
