import secrets

from sqlmodel import Field, SQLModel

from app.common.crypto import sha256


class RecoveryCode(SQLModel, table=True):
    __tablename__ = "auth_recoverycode"  # pyright: ignore[reportAssignmentType]

    id: int = Field(
        default=None,
        primary_key=True,
    )
    totp_id: int = Field(
        foreign_key="auth_totp.id",
        ondelete="CASCADE",
        index=True,
    )
    code_hash: str = Field(max_length=64)

    @classmethod
    def generate(cls, totp_id: int) -> tuple[RecoveryCode, str]:
        """
        Generate a new recover code for the provided TOTP ID
        """
        code = secrets.token_hex(8)
        recovery_code = cls(
            totp_id=totp_id,
            code_hash=sha256(code),
        )
        return recovery_code, code
