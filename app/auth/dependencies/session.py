from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, Response, status
from sqlmodel import Session, func, select

from app.auth.common import set_session_cookie
from app.auth.models.usersession import UserSession
from app.common.http import create_http_exception_response
from app.database import get_session

credential_exception = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Not authorized",
)

credential_exception_responses = {
    **create_http_exception_response(401, "Not authorized"),
}


def get_user_session(
    session: Annotated[Session, Depends(get_session)],
    session_id: Annotated[str | None, Cookie()] = None,
) -> UserSession:
    """
    Verify that a login session was provided BUT do not confirm if login was
    completed; this is useful only for the /login/otp* routes
    """
    user_session = session.exec(
        select(UserSession)
        .where(UserSession.id == session_id)
        .where(UserSession.expires > func.now())
        .with_for_update(),
    ).one_or_none()
    if user_session is None:
        raise credential_exception
    return user_session


get_user_session_responses = {
    **credential_exception_responses,
}


def get_user_session_completed(
    response: Response,
    session: Annotated[Session, Depends(get_session)],
    user_session: Annotated[UserSession, Depends(get_user_session)],
) -> UserSession:
    """
    Verify that a login session was provided AND that it was completed; also
    refresh the expiry time if it is going to occur soon
    """
    if not user_session.completed:
        raise credential_exception
    now = datetime.now(UTC)
    if user_session.expires < now + timedelta(minutes=30):
        user_session.expires = now + timedelta(hours=1)
        session.add(session)
        session.commit()
        set_session_cookie(response, user_session)
    return user_session


get_user_session_completed_responses = {
    **get_user_session_responses,
}
