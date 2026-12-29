import os
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Response, UploadFile, status
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from app.auth.dependencies.session import (
    get_user_session_completed,
    get_user_session_completed_responses,
)
from app.common.database import (
    get_or_404,
    get_or_404_responses,
    rel,
)
from app.common.upload import (
    get_upload_path,
    upload_file,
)
from app.database import get_session
from app.registry.models.document import (
    Document,
    DocumentPublic,
)

router = APIRouter(
    prefix="/documents",
    dependencies=[Depends(get_user_session_completed)],
    responses={**get_user_session_completed_responses},
)


@router.get(
    "",
    summary="Get a list of all documents",
    operation_id="registryDocuments",
)
def documents(
    session: Annotated[Session, Depends(get_session)],
) -> list[DocumentPublic]:
    return [
        DocumentPublic.model_validate(d)
        for d in session.exec(
            select(Document).options(
                selectinload(rel(Document.category)),
            ),
        )
    ]


@router.post(
    "",
    summary="Create a new document",
    operation_id="registryDocumentsCreate",
)
def documents_create(
    file: Annotated[UploadFile, File()],
    name: Annotated[str, Form()],
    category_id: Annotated[int, Form()],
    session: Annotated[Session, Depends(get_session)],
    upload_path: Annotated[Path, Depends(get_upload_path)],
) -> DocumentPublic:
    document = Document.model_validate(
        {
            "name": name,
            "category_id": category_id,
            "filename": file.filename,
            "filesize": file.size,
            "filetype": file.content_type,
        },
    )
    session.add(document)
    session.flush()
    upload_file(file, str(upload_path / document.relative_path))
    session.commit()
    session.refresh(document)
    return DocumentPublic.model_validate(document)


@router.get(
    "/{id}/download",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Download a document",
    responses={**get_or_404_responses},
    operation_id="registryDocumentsByIdDownload",
)
def documents_by_id_download(
    id: int,
    session: Annotated[Session, Depends(get_session)],
    upload_path: Annotated[Path, Depends(get_upload_path)],
    response: Response,
) -> None:
    document = get_or_404(
        session.exec(
            select(Document).where(Document.id == id),
        ).one_or_none(),
    )
    response.headers["X-Accel-Redirect"] = str(
        upload_path / document.relative_path,
    )
    response.headers["Content-Type"] = document.filetype
    response.headers["Content-Disposition"] = (
        f'attachment; filename="{document.filename}"'
    )


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a specific document",
    responses={**get_or_404_responses},
    operation_id="registryDocumentsByIdDelete",
)
def documents_by_id_delete(
    id: int,
    session: Annotated[Session, Depends(get_session)],
    upload_path: Annotated[Path, Depends(get_upload_path)],
) -> None:
    document = get_or_404(
        session.exec(
            select(Document).where(Document.id == id).with_for_update(),
        ).one_or_none(),
    )
    os.unlink(upload_path / document.relative_path)
    session.delete(document)
    session.commit()
