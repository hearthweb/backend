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
from app.finance.models.account import (
    Account,
    AccountRead,
    AccountWrite,
)
from app.finance.models.line import (
    Line,
    LineRead,
)

router = APIRouter(
    prefix="/accounts",
    dependencies=[Depends(get_user_session_completed)],
    responses={**get_user_session_completed_responses},
)


@router.get(
    "",
    summary="Get a list of all accounts",
    operation_id="financeAccounts",
)
def accounts(
    session: Annotated[Session, Depends(get_session)],
) -> list[AccountRead]:
    return [AccountRead.model_validate(a) for a in session.exec(select(Account))]


@router.post(
    "",
    summary="Create a new account",
    operation_id="financeAccountsCreate",
)
def accounts_create(
    body: AccountWrite,
    session: Annotated[Session, Depends(get_session)],
) -> AccountRead:
    account = Account.model_validate(body)
    session.add(account)
    session.commit()
    session.refresh(account)
    return account


@router.get(
    "/{id}",
    summary="Get a specific account",
    responses={**get_or_404_responses},
    operation_id="financeAccountsById",
)
def accounts_by_id(
    id: int,
    session: Annotated[Session, Depends(get_session)],
) -> AccountRead:
    return get_or_404(
        session.exec(
            select(Account).where(Account.id == id),
        ).one_or_none(),
    )


@router.get(
    "/{id}/lines",
    summary="Get lines that belong to a specific account",
    operation_id="financeAccountsByIdLines",
)
def accounts_by_id_lines(
    id: int,
    session: Annotated[Session, Depends(get_session)],
) -> list[LineRead]:
    return [
        LineRead.model_validate(l)
        for l in session.exec(select(Line).where(Line.account_id == id))
    ]


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a specific account",
    responses={**get_or_404_responses},
    operation_id="financeAccountsByIdDelete",
)
def accounts_by_id_delete(
    id: int,
    session: Annotated[Session, Depends(get_session)],
) -> None:
    account = get_or_404(
        session.exec(
            select(Account).where(Account.id == id),
        ).one_or_none(),
    )
    session.delete(account)
    session.commit()
