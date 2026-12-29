from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from app.auth.dependencies.session import (
    get_user_session_completed,
    get_user_session_completed_responses,
)
from app.common.database import (
    get_or_404,
    get_or_404_responses,
    rel,
)
from app.database import get_session
from app.finance.models.line import Line
from app.finance.models.tag import Tag
from app.finance.models.transaction import (
    Transaction,
    TransactionCreate,
    TransactionPublic,
    TransactionRead,
)

router = APIRouter(
    prefix="/transactions",
    dependencies=[Depends(get_user_session_completed)],
    responses={**get_user_session_completed_responses},
)


@router.get(
    "",
    summary="Get a list of all transactions",
    operation_id="financeTransactions",
)
def transactions(
    session: Annotated[Session, Depends(get_session)],
) -> list[TransactionRead]:
    return [
        TransactionRead.model_validate(t) for t in session.exec(select(Transaction))
    ]


@router.post(
    "",
    summary="Create a new transaction",
    operation_id="financeTransactionsCreate",
)
def transactions_create(
    body: TransactionCreate,
    session: Annotated[Session, Depends(get_session)],
) -> TransactionRead:
    transaction = Transaction.model_validate(body.transaction)
    session.add(transaction)
    session.flush()
    for l in body.lines:
        line = Line.model_validate(
            l,
            update={
                "tags": [Tag.get_or_create(session, tag) for tag in l.tags],
                "transaction_id": transaction.id,
            },
        )
        session.add(line)
    session.commit()
    session.refresh(transaction)
    return transaction


@router.get(
    "/{id}",
    summary="Get a specific transaction",
    responses={**get_or_404_responses},
    operation_id="financeTransactionsById",
)
def transactions_by_id(
    id: int,
    session: Annotated[Session, Depends(get_session)],
) -> TransactionPublic:
    return TransactionPublic.model_validate(
        get_or_404(
            session.exec(
                select(Transaction)
                .where(Transaction.id == id)
                .options(
                    selectinload(rel(Transaction.lines)).options(
                        selectinload(rel(Line.account)),
                        selectinload(rel(Line.tags)),
                    ),
                ),
            ).one_or_none(),
        ),
    )


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a specific transaction",
    responses={**get_or_404_responses},
    operation_id="financeTransactionsByIdDelete",
)
def transactions_by_id_delete(
    id: int,
    session: Annotated[Session, Depends(get_session)],
) -> None:
    transaction = get_or_404(
        session.exec(
            select(Transaction).where(Transaction.id == id).with_for_update(),
        ).one_or_none(),
    )
    session.delete(transaction)
    session.commit()
