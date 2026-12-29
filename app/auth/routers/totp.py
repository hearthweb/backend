from datetime import datetime
from typing import Annotated

import pyotp
from fastapi import APIRouter, Depends, status
from sqlmodel import Session, col, delete, func, select

from app.auth.dependencies.session import (
    get_user_session_completed,
    get_user_session_completed_responses,
)
from app.auth.models.recoverycode import RecoveryCode
from app.auth.models.totp import (
    Totp,
    TotpCreateParams,
    TotpRead,
    TotpRecoveryCodes,
    TotpSecret,
    TotpVerifyParams,
)
from app.auth.models.usersession import UserSession
from app.auth.routers.sessions import (
    credential_exception,
    credential_exception_responses,
)
from app.common.database import (
    get_or_404,
    get_or_404_responses,
)
from app.common.time import get_current_time
from app.database import get_session

router = APIRouter(
    prefix="/totp",
    responses={**get_user_session_completed_responses},
)


@router.get(
    "",
    summary="Get current TOTP info",
    responses={**get_or_404_responses},
    operation_id="authTotpInfo",
)
def info(
    session: Annotated[Session, Depends(get_session)],
    user_session: Annotated[UserSession, Depends(get_user_session_completed)],
) -> TotpRead:
    totp = get_or_404(
        session.exec(
            select(Totp).where(Totp.user_id == user_session.user_id),
        ).one_or_none(),
    )
    num_recovery_codes = session.exec(
        select(func.count())
        .select_from(RecoveryCode)
        .where(RecoveryCode.totp_id == totp.id),
    ).one()
    return TotpRead(
        enabled=bool(totp.encrypted_secret),
        verified=not bool(totp.encrypted_secret_new),
        num_recovery_codes=num_recovery_codes,
    )


@router.post(
    "",
    summary="Create a new TOTP key",
    responses={**credential_exception_responses},
    operation_id="authTotpCreate",
)
def create(
    body: TotpCreateParams,
    session: Annotated[Session, Depends(get_session)],
    user_session: Annotated[UserSession, Depends(get_user_session_completed)],
    current_time: Annotated[datetime, Depends(get_current_time)],
) -> TotpSecret:
    totp = session.exec(
        select(Totp).where(Totp.user_id == user_session.user_id).with_for_update(),
    ).one_or_none()
    if totp is None:
        if not user_session.user.verify_password(body.password):
            raise credential_exception
        totp = Totp(user_id=user_session.user_id)
    else:
        if not totp.verify_code(totp.encrypted_secret, body.code, current_time):
            raise credential_exception
    secret = pyotp.random_base32()
    totp.set_secret(secret)
    session.add(totp)
    session.commit()
    return TotpSecret(secret=secret)


@router.post(
    "/verify",
    summary="Verify TOTP info",
    responses={
        **get_or_404_responses,
        **credential_exception_responses,
    },
    operation_id="authTotpVerify",
)
def verify(
    body: TotpVerifyParams,
    session: Annotated[Session, Depends(get_session)],
    user_session: Annotated[UserSession, Depends(get_user_session_completed)],
    current_time: Annotated[datetime, Depends(get_current_time)],
) -> TotpRecoveryCodes:
    totp = get_or_404(
        session.exec(
            select(Totp).where(Totp.user_id == user_session.user_id).with_for_update(),
        ).one_or_none(),
    )
    if not totp.verify_code(totp.encrypted_secret_new, body.code, current_time):
        raise credential_exception
    totp.encrypted_secret = totp.encrypted_secret_new
    totp.encrypted_secret_new = ""
    session.add(totp)
    session.flush()
    session.exec(
        delete(RecoveryCode).where(col(RecoveryCode.totp_id) == totp.id),
    )
    codes: list[str] = []
    for _ in range(8):
        recovery_code, code = RecoveryCode.generate(totp.id)
        session.add(recovery_code)
        codes.append(code)
    session.commit()
    return TotpRecoveryCodes(codes=codes)


@router.delete(
    "",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        **get_or_404_responses,
        **credential_exception_responses,
    },
    summary="Delete current TOTP key",
    operation_id="authTotpDelete",
)
def totp_delete(
    session: Annotated[Session, Depends(get_session)],
    user_session: Annotated[UserSession, Depends(get_user_session_completed)],
    current_time: Annotated[datetime, Depends(get_current_time)],
    code: str,
) -> None:
    totp = get_or_404(
        session.exec(
            select(Totp).where(Totp.user_id == user_session.user_id).with_for_update(),
        ).one_or_none(),
    )
    if not totp.verify_code(totp.encrypted_secret, code, current_time):
        raise credential_exception
    session.delete(totp)
    session.commit()
