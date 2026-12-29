from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlmodel import Session, select

from app.auth.dependencies.session import (
    get_user_session_completed,
    get_user_session_completed_responses,
)
from app.common.database import (
    get_or_404,
    get_or_404_responses,
)
from app.database import get_session
from app.registry.models.credential import (
    Credential,
    CredentialRead,
    CredentialWrite,
)

router = APIRouter(
    prefix="/credentials",
    dependencies=[Depends(get_user_session_completed)],
    responses={**get_user_session_completed_responses},
)


@router.get(
    "",
    summary="Get a list of all credentials",
    operation_id="registryCredentials",
)
def credentials(
    session: Annotated[Session, Depends(get_session)],
) -> Sequence[CredentialRead]:
    return session.exec(select(Credential)).all()


@router.post(
    "",
    summary="Create a new credential",
    operation_id="registryCredentialsCreate",
)
def credentials_create(
    body: CredentialWrite,
    session: Annotated[Session, Depends(get_session)],
) -> CredentialRead:
    credential = Credential.model_validate(body)
    session.add(credential)
    session.commit()
    session.refresh(credential)
    return credential


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a specific credential",
    responses={**get_or_404_responses},
    operation_id="registryCredentialsByIdDelete",
)
def credentials_by_id_delete(
    id: int,
    session: Annotated[Session, Depends(get_session)],
) -> None:
    credential = get_or_404(
        session.exec(
            select(Credential).where(Credential.id == id).with_for_update(),
        ).one_or_none(),
    )
    session.delete(credential)
    session.commit()
