from sqlmodel import Field, SQLModel


class CredentialWrite(SQLModel):
    service: str = Field(max_length=255)
    username_or_email: str = Field(
        default="",
        max_length=255,
    )
    password: str = Field(
        default="",
        max_length=255,
    )


class CredentialRead(CredentialWrite):
    id: int = Field(
        default=None,
        primary_key=True,
    )


class Credential(CredentialRead, table=True):
    __tablename__ = "registry_credential"  # pyright: ignore[reportAssignmentType]
