from collections.abc import Generator
from contextlib import contextmanager

from sqlmodel import Session, SQLModel, create_engine

from app.auth.models import *
from app.config import Environment, settings
from app.finance.models import *
from app.registry.models import *

connect_args = (
    {"check_same_thread": False} if settings.ENVIRONMENT == Environment.DEV else {}
)

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=(settings.ENVIRONMENT == Environment.DEV),
)


@contextmanager
def session_scope() -> Generator[Session]:
    session = Session(engine)
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_session() -> Generator[Session]:
    with session_scope() as session:
        yield session


def init_db() -> None:
    SQLModel.metadata.create_all(engine)
