from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Response, status
from sqlmodel import Session, col, delete, select

from app.auth.common import set_session_cookie
from app.auth.dependencies.session import (
    get_user_session,
    get_user_session_completed,
    get_user_session_completed_responses,
    get_user_session_responses,
)
from app.auth.models.recoverycode import RecoveryCode
from app.auth.models.totp import Totp
from app.auth.models.user import (
    User,
    UserRead,
)
from app.auth.models.usersession import (
    UserSession,
    UserSessionLogin,
    UserSessionLoginSucceeded,
    UserSessionLoginTotp,
    UserSessionLoginTotpRecoveryCode,
    UserSessionLoginTOTPRequired,
)
from app.common.crypto import sha256
from app.common.http import create_http_exception_response
from app.common.time import get_current_time
from app.database import get_session

router = APIRouter(prefix="/sessions")

credential_exception = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Invalid credentials",
)

credential_exception_responses = {
    **create_http_exception_response(401, "Invalid credentials"),
}


@router.post(
    "/login",
    summary="Begin login with an email and password",
    responses={**credential_exception_responses},
    operation_id="authSessionLogin",
)
def login(
    session: Annotated[Session, Depends(get_session)],
    body: UserSessionLogin,
    response: Response,
    user_agent: Annotated[str, Header()] = "Unknown",
) -> UserSessionLoginSucceeded | UserSessionLoginTOTPRequired:

    # Find the user that corresponds with the provided email
    user = session.exec(
        select(User).where(User.email == body.email),
    ).one_or_none()

    # If no user was found, perform a dummy password verification to thwart
    # timing attacks; otherwise, verify the user's password
    if user is None:
        User.dummy_verify_password(body.password)
        raise credential_exception
    if not user.verify_password(body.password):
        raise credential_exception

    # Password authentication was successful, check for TOTP
    totp = session.exec(select(Totp).where(Totp.user_id == user.id)).one_or_none()
    totp_required = totp is not None and totp.encrypted_secret

    # Create the login session
    expires = datetime.now(UTC) + timedelta(hours=1)
    user_session = UserSession(
        user_id=user.id,
        user_agent=user_agent,
        completed=not totp_required,
        expires=expires,
    )
    session.add(user_session)
    session.commit()

    # Set the session cookie
    set_session_cookie(response, user_session)

    # Return the appropriate response
    if totp_required:
        return UserSessionLoginTOTPRequired()
    return UserSessionLoginSucceeded.model_validate(user)


@router.post(
    "/login/totp",
    summary="Complete login with a TOTP",
    responses={
        **get_user_session_responses,
        **credential_exception_responses,
    },
    operation_id="authSessionLoginTotp",
)
def login_totp(
    session: Annotated[Session, Depends(get_session)],
    body: UserSessionLoginTotp,
    user_session: Annotated[UserSession, Depends(get_user_session)],
    current_time: Annotated[datetime, Depends(get_current_time)],
) -> UserRead:
    totp = session.exec(
        select(Totp).where(Totp.user_id == user_session.user_id),
    ).one_or_none()
    if (
        totp is None
        or not totp.encrypted_secret
        or not totp.verify_code(
            totp.encrypted_secret,
            body.code,
            current_time,
        )
    ):
        raise credential_exception
    user_session.completed = True
    session.add(user_session)
    session.commit()
    return user_session.user


@router.post(
    "/login/totp/recovery",
    summary="Complete login with a TOTP recovery code",
    responses={
        **get_user_session_responses,
        **credential_exception_responses,
    },
    operation_id="authSessionLoginTotpRecovery",
)
def login_totp_recover(
    session: Annotated[Session, Depends(get_session)],
    body: UserSessionLoginTotpRecoveryCode,
    user_session: Annotated[UserSession, Depends(get_user_session)],
) -> UserRead:
    recovery = session.exec(
        select(RecoveryCode)
        .join(Totp)
        .where(Totp.user_id == user_session.user_id)
        .where(RecoveryCode.code_hash == sha256(body.code)),
    ).one_or_none()
    if recovery is None:
        raise credential_exception
    user_session.completed = True
    session.add(user_session)
    session.delete(recovery)
    session.commit()
    return user_session.user


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="End the current session",
    responses={**get_user_session_completed_responses},
    operation_id="authSessionLogout",
)
def logout(
    session: Annotated[Session, Depends(get_session)],
    user_session: Annotated[UserSession, Depends(get_user_session_completed)],
) -> None:
    session.delete(user_session)
    session.commit()


@router.post(
    "/logout/all",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="End all active sessions for the current user",
    responses={**get_user_session_completed_responses},
    operation_id="authSessionLogoutAll",
)
def logout_all(
    session: Annotated[Session, Depends(get_session)],
    user_session: Annotated[UserSession, Depends(get_user_session_completed)],
) -> None:
    session.exec(
        delete(UserSession).where(col(UserSession.user_id) == user_session.user_id),
    )
