from sqlmodel import Field, Session, SQLModel, select


class TagWrite(SQLModel):
    name: str = Field(
        max_length=40,
        index=True,
    )
    color: str = Field(
        default="000000",
        max_length=6,
    )


class TagRead(TagWrite):
    id: int = Field(
        default=None,
        primary_key=True,
    )


class Tag(TagRead, table=True):
    __tablename__ = "finance_tag"  # pyright: ignore[reportAssignmentType]

    @staticmethod
    def get_or_create(session: Session, name: str) -> Tag:
        tag = session.exec(
            select(Tag).where(Tag.name == name),
        ).first()
        if tag is None:
            tag = Tag(name=name)
            session.add(Tag)
            session.flush()
        return tag
