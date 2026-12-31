from datetime import datetime
from decimal import Decimal

from sqlmodel import Field, Relationship, SQLModel

from app.common.database import Currency, TZDateTime
from app.finance.models.line import (
    Line,
    LineCreate,
    LinePublic,
)


class TransactionWrite(SQLModel):
    date: datetime = Field(sa_type=TZDateTime())
    summary: str = Field(max_length=200)
    description: str = ""
    amount: Decimal = Field(
        default=Decimal(0),
        sa_type=Currency(),
    )


class TransactionCreate(SQLModel):
    transaction: TransactionWrite
    lines: list[LineCreate] = []


class TransactionRead(TransactionWrite):
    id: int = Field(
        default=None,
        primary_key=True,
    )


class Transaction(TransactionRead, table=True):
    __tablename__ = "finance_transaction"  # pyright: ignore[reportAssignmentType]

    lines: list[Line] = Relationship()


class TransactionPublic(TransactionRead):
    lines: list[LinePublic]
