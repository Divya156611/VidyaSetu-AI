"""
Database engine and session management for VidyaSetu AI.

Supports SQLite out of the box and can be switched to PostgreSQL via DATABASE_URL
without rewriting any repository or UI code.
"""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from config.settings import DATA_DIR, DATABASE_URL
from database.models import Base


def _ensure_sqlite_parent_dir(db_url: str) -> None:
    """Create parent folder for file-based SQLite databases if needed."""
    if db_url.startswith("sqlite:///"):
        raw_path = db_url.replace("sqlite:///", "", 1)
        if raw_path != ":memory:":
            Path(raw_path).parent.mkdir(parents=True, exist_ok=True)


def create_db_engine(db_url: str | None = None) -> Engine:
    """Create a configured SQLAlchemy Engine."""
    url = db_url or DATABASE_URL
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    _ensure_sqlite_parent_dir(url)

    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    engine = create_engine(url, connect_args=connect_args, future=True)

    if url.startswith("sqlite"):
        @event.listens_for(engine, "connect")
        def _set_sqlite_pragma(dbapi_connection, _connection_record) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


ENGINE: Engine = create_db_engine()
SessionLocal = sessionmaker(bind=ENGINE, autoflush=False, autocommit=False, expire_on_commit=False)


def init_db(engine: Engine | None = None) -> None:
    """Create all database tables if they do not yet exist."""
    target_engine = engine or ENGINE
    Base.metadata.create_all(bind=target_engine)


@contextmanager
def get_session(session_factory: sessionmaker | None = None) -> Iterator[Session]:
    """Provide a transactional SQLAlchemy session scope."""
    factory = session_factory or SessionLocal
    session: Session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
