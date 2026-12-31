from decimal import Decimal

from sqlalchemy import event
from sqlalchemy.orm.mapper import Mapper
from sqlmodel import Field, Relationship, SQLModel

from app.common.database import Currency
from app.finance.models.account import Account, AccountRead
from app.finance.models.tag import Tag, TagRead
from app.finance.models.taglinelink import TagLineLink


class LineBase(SQLModel):
    summary: str = Field(max_length=200)
    account_id: int = Field(foreign_key="finance_account.id")
    amount: Decimal = Field(Decimal(0), sa_type=Currency())


class LineWrite(LineBase):
    transaction_id: int = Field(foreign_key="finance_transaction.id")


class LineCreate(LineBase):
    tags: list[str] = []


class LineRead(LineWrite):
    id: int = Field(
        default=None,
        primary_key=True,
    )


class Line(LineRead, table=True):
    __tablename__ = "finance_line"  # pyright: ignore[reportAssignmentType]

    account: Account = Relationship()
    tags: list[Tag] = Relationship(link_model=TagLineLink)


class LinePublic(LineRead):
    account: AccountRead
    tags: list[TagRead]


@event.listens_for(Line, "mapper_configured")
def _set_active_history(mapper: Mapper[Line], cls: type[Line]):
    """
    In order to calculate deltas later, the original values for account_id,
    amount, and transaction_id need to be preserved.
    """

    mapper.attrs["account_id"].class_attribute.impl.active_history = True
    mapper.attrs["amount"].class_attribute.impl.active_history = True
    mapper.attrs["transaction_id"].class_attribute.impl.active_history = True
