from datetime import datetime
from pathlib import Path

from sqlalchemy import BigInteger
from sqlmodel import Field, Relationship, SQLModel, func

from app.common.database import TZDateTime
from app.registry.models.category import Category, CategoryRead


class DocumentWrite(SQLModel):
    name: str = Field(max_length=255)
    category_id: int = Field(
        foreign_key="registry_category.id",
        index=True,
    )


class DocumentRead(DocumentWrite):
    id: int = Field(
        default=None,
        primary_key=True,
    )
    date: datetime = Field(
        default=None,
        sa_type=TZDateTime(),
        sa_column_kwargs={
            "server_default": func.now(),
        },
    )

    filename: str = Field(max_length=255)
    filesize: int = Field(sa_type=BigInteger())
    filetype: str = Field(max_length=100)


class Document(DocumentRead, table=True):
    __tablename__ = "registry_document"  # pyright: ignore[reportAssignmentType]

    category: Category = Relationship()

    @property
    def relative_path(self) -> str:
        return str(Path("documents") / str(self.id))


class DocumentPublic(DocumentRead):
    category: CategoryRead
