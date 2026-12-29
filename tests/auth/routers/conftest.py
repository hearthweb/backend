import pytest
from sqlmodel import Session

from app.auth.models.recoverycode import RecoveryCode
from app.auth.models.totp import Totp
from app.auth.models.user import User

from . import TOTP_SECRET


@pytest.fixture(name="totp")
def totp_fixture(
    session: Session,
    user: User,
) -> Totp:
    totp = Totp(user_id=user.id)
    totp.set_secret(TOTP_SECRET)
    session.add(totp)
    session.commit()
    return totp


@pytest.fixture(name="totp_verified")
def totp_verified_fixture(
    session: Session,
    totp: Totp,
) -> Totp:
    totp.encrypted_secret = totp.encrypted_secret_new
    totp.encrypted_secret_new = ""
    session.add(totp)
    session.commit()
    return totp


@pytest.fixture(name="recovery_code")
def recovery_code(
    session: Session,
    user: User,
    totp_verified: Totp,
) -> str:
    recovery_code, code = RecoveryCode.generate(totp_verified.id)
    session.add(recovery_code)
    session.commit()
    return code
