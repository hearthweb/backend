from datetime import datetime

from cryptography.fernet import Fernet
from pyotp.totp import TOTP
from sqlmodel import Field, SQLModel

from app.config import settings


class Totp(SQLModel, table=True):
    __tablename__ = "auth_totp"  # pyright: ignore[reportAssignmentType]

    id: int = Field(
        default=None,
        primary_key=True,
    )
    user_id: int = Field(
        foreign_key="auth_user.id",
        ondelete="CASCADE",
        unique=True,
        index=True,
    )
    encrypted_secret: str = Field(
        default="",
        max_length=140,
    )
    encrypted_secret_new: str = Field(
        default="",
        max_length=140,
    )
    last_code: str = Field(
        default="",
        max_length=6,
    )

    @staticmethod
    def _fernet() -> Fernet:
        return Fernet(settings.TOTP_ENCRYPTION_KEY.encode())

    @classmethod
    def _totp(cls, encrypted_secret: str) -> TOTP:
        return TOTP(cls._fernet().decrypt(encrypted_secret).decode())

    @classmethod
    def verify_code(
        cls,
        encrypted_secret: str,
        code: str,
        current_time: datetime,
    ) -> bool:
        return cls._totp(encrypted_secret).verify(code, for_time=current_time)

    def set_secret(self, secret: str) -> None:
        self.encrypted_secret_new = self._fernet().encrypt(secret.encode()).decode()


class TotpRead(SQLModel):
    enabled: bool
    verified: bool
    num_recovery_codes: int


class TotpCreateParams(SQLModel):
    password: str = ""
    code: str = ""


class TotpSecret(SQLModel):
    secret: str


class TotpVerifyParams(SQLModel):
    code: str


class TotpRecoveryCodes(SQLModel):
    codes: list[str]
