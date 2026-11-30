from collections.abc import Generator
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


def _sync_database_url() -> str:
    return get_settings().DATABASE_URL.replace("+asyncpg", "+psycopg")


engine = create_engine(_sync_database_url(), pool_pre_ping=True)

sync_session_factory = sessionmaker(engine, expire_on_commit=False)


@contextmanager
def get_sync_session() -> Generator[Session]:
    with sync_session_factory() as session:
        yield session
