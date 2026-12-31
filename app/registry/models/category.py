from sqlmodel import Field, SQLModel


class CategoryWrite(SQLModel):
    name: str = Field(max_length=100)


class CategoryRead(CategoryWrite):
    id: int = Field(
        default=None,
        primary_key=True,
    )


class Category(CategoryRead, table=True):
    __tablename__ = "registry_category"  # pyright: ignore[reportAssignmentType]
