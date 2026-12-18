from contextlib import contextmanager
from contextvars import ContextVar
from typing import List, Optional

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from config import DATABASE_URL

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
    future=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)

# Stack of active sessions, so audit entries can join the caller's transaction.
# (Opening a second writer on SQLite while the first holds a write lock would deadlock.)
_active_sessions: ContextVar[tuple] = ContextVar("active_sessions", default=())


def current_session() -> Optional[Session]:
    stack = _active_sessions.get()
    return stack[-1] if stack else None


@contextmanager
def session_scope():
    session = SessionLocal()
    token = _active_sessions.set(_active_sessions.get() + (session,))
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        _active_sessions.reset(token)
        session.close()


def init_db():
    from database.models import Base
    Base.metadata.create_all(bind=engine)
