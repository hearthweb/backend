import secrets
from datetime import datetime
from typing import Literal

from sqlmodel import Field, Relationship, SQLModel

from app.auth.models.user import (
    User,
    UserRead,
)
from app.common.database import TZDateTime


class UserSession(SQLModel, table=True):
    __tablename__ = "auth_user_session"  # pyright: ignore[reportAssignmentType]

    id: str = Field(
        default_factory=lambda: secrets.token_hex(32),
        max_length=64,
        primary_key=True,
    )
    user_id: int = Field(
        foreign_key="auth_user.id",
        ondelete="CASCADE",
        index=True,
    )
    user: User = Relationship()
    user_agent: str = ""
    completed: bool = Field(default=False)
    expires: datetime = Field(sa_type=TZDateTime)


class UserSessionLogin(SQLModel):
    email: str
    password: str


class UserSessionLoginTotp(SQLModel):
    code: str


class UserSessionLoginTotpRecoveryCode(SQLModel):
    code: str


class UserSessionLoginSucceeded(UserRead):
    status: Literal["success"] = "success"


class UserSessionLoginTOTPRequired(SQLModel):
    status: Literal["totp_required"] = "totp_required"
