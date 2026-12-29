from collections.abc import Generator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, StaticPool, create_engine

from app.auth.models.user import User
from app.auth.models.usersession import UserSession
from app.common.time import get_current_time
from app.common.upload import get_upload_path
from app.database import get_session
from app.main import app

from . import (
    USER_EMAIL,
    USER_PASSWORD,
)


@pytest.fixture(name="session")
def session_fixture() -> Generator[Session]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client", autouse=True)
def client_fixture(
    session: Session,
    tmp_path: str,
) -> Generator[TestClient]:

    def override_get_current_time() -> datetime:
        return datetime(2000, 1, 1, tzinfo=UTC)

    def override_get_session() -> Generator[Session]:
        yield session

    def override_get_upload_path() -> Path:
        return Path(tmp_path)

    app.dependency_overrides[get_current_time] = override_get_current_time
    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_upload_path] = override_get_upload_path
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture(name="user")
def user_fixture(session: Session) -> User:
    user = User(email=USER_EMAIL)
    user.set_password(USER_PASSWORD)
    session.add(user)
    session.commit()
    return user


@pytest.fixture(name="logged_in_user")
def logged_in_user_fixture(
    session: Session,
    client: TestClient,
    user: User,
) -> User:
    user_session = UserSession(
        user_id=user.id,
        expires=get_current_time() + timedelta(hours=1),
        completed=True,
    )
    session.add(user_session)
    session.commit()
    client.cookies.set(
        "session_id",
        user_session.id,
    )
    return user
