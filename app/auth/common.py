from fastapi import Response

from app.auth.models.usersession import UserSession
from app.config import Environment, settings


def set_session_cookie(
    response: Response,
    user_session: UserSession,
) -> None:
    response.set_cookie(
        key="session_id",
        value=user_session.id,
        httponly=True,
        secure=settings.ENVIRONMENT == Environment.PROD,
        expires=user_session.expires,
    )
