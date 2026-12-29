from datetime import UTC, datetime
from decimal import Decimal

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


def test_finance_line_create(
    account: Account,
    transaction: Transaction,
    session: Session,
):
    line = Line(
        summary=LINE_SUMMARY,
        account_id=account.id,
        amount=LINE_AMOUNT,
        transaction_id=transaction.id,
    )
    session.add(line)
    session.commit()
    session.refresh(account)
    assert account.balance == LINE_AMOUNT
    assert transaction.amount == LINE_AMOUNT


def test_finance_line_delete(
    account: Account,
    transaction: Transaction,
    line: Line,
    session: Session,
):
    session.delete(line)
    session.commit()
    session.refresh(account)
    assert account.balance == Decimal(0)
    assert transaction.amount == Decimal(0)


def test_finance_line_change_account_id(
    account: Account,
    line: Line,
    session: Session,
):
    account2 = Account(name=ACCOUNT_NAME)
    session.add(account2)
    session.commit()
    line.account_id = account2.id
    session.add(line)
    session.commit()
    assert account.balance == Decimal(0)
    assert account2.balance == LINE_AMOUNT


def test_finance_line_change_amount(
    account: Account,
    transaction: Transaction,
    line: Line,
    session: Session,
):
    new_amount = LINE_AMOUNT + Decimal(25)
    line.amount = new_amount
    session.add(line)
    session.commit()
    assert account.balance == new_amount
    assert transaction.amount == new_amount


def test_finance_line_change_transaction_id(
    transaction: Transaction,
    line: Line,
    session: Session,
):
    transaction2 = Transaction(
        date=datetime.now(tz=UTC),
        summary=TRANSACTION_SUMMARY,
    )
    session.add(transaction2)
    session.commit()
    line.transaction_id = transaction2.id
    session.add(line)
    session.commit()
    assert transaction.amount == Decimal(0)
    assert transaction2.amount == LINE_AMOUNT
