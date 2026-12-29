from pathlib import Path

import pytest
from sqlmodel import Session

from app.registry.models.category import Category
from app.registry.models.credential import Credential
from app.registry.models.document import Document

from . import (
    CATEGORY_NAME,
    CREDENTIAL_PASSWORD,
    CREDENTIAL_SERVICE,
    CREDENTIAL_USERNAME,
    DOCUMENT_CONTENT,
    DOCUMENT_FILENAME,
    DOCUMENT_FILETYPE,
    DOCUMENT_NAME,
)


@pytest.fixture(name="category")
def category(
    session: Session,
):
    category = Category(name=CATEGORY_NAME)
    session.add(category)
    session.commit()
    return category


@pytest.fixture(name="credential")
def credential(session: Session):
    credential = Credential(
        service=CREDENTIAL_SERVICE,
        username_or_email=CREDENTIAL_USERNAME,
        password=CREDENTIAL_PASSWORD,
    )
    session.add(credential)
    session.commit()
    return credential


@pytest.fixture(name="document")
def document(
    session: Session,
    category: Category,
    tmp_path: str,
):
    document = Document(
        name=DOCUMENT_NAME,
        category_id=category.id,
        filename=DOCUMENT_FILENAME,
        filesize=len(DOCUMENT_CONTENT),
        filetype=DOCUMENT_FILETYPE,
    )
    session.add(document)
    session.flush()
    p = Path(tmp_path) / document.relative_path
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w") as f:
        f.write(DOCUMENT_CONTENT)
    session.commit()
    return document
