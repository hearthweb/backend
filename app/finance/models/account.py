from decimal import Decimal

from sqlmodel import Field, SQLModel

from app.common.database import Currency


class AccountWrite(SQLModel):
    name: str = Field(max_length=100)
    description: str = ""
    balance: Decimal = Field(
        default=Decimal(0),
        sa_type=Currency(),
    )
    active: bool = Field(default=True)


class AccountRead(AccountWrite):
    id: int = Field(
        default=None,
        primary_key=True,
    )


class Account(AccountRead, table=True):
    __tablename__ = "finance_account"  # pyright: ignore[reportAssignmentType]
