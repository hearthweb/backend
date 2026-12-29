from datetime import UTC, datetime

import pytest
from sqlmodel import Session

from app.finance.models.account import Account
from app.finance.models.line import Line
from app.finance.models.transaction import Transaction

from . import (
    ACCOUNT_NAME,
    LINE_AMOUNT,
    LINE_SUMMARY,
    TRANSACTION_SUMMARY,
)


@pytest.fixture(name="account")
def account(
    session: Session,
) -> Account:
    account = Account(name=ACCOUNT_NAME)
    session.add(account)
    session.commit()
    return account


@pytest.fixture(name="transaction")
def transaction(
    session: Session,
) -> Transaction:
    transaction = Transaction(
        date=datetime.now(tz=UTC),
        summary=TRANSACTION_SUMMARY,
    )
    session.add(transaction)
    session.commit()
    return transaction


@pytest.fixture(name="line")
def line(
    session: Session,
    account: Account,
    transaction: Transaction,
):
    line = Line(
        summary=LINE_SUMMARY,
        account_id=account.id,
        amount=LINE_AMOUNT,
        transaction_id=transaction.id,
    )
    session.add(line)
    session.commit()
    return line
