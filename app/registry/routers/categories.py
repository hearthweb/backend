from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.auth.dependencies.session import (
    get_user_session_completed,
    get_user_session_completed_responses,
)
from app.database import get_session
from app.registry.models.category import Category

router = APIRouter(
    prefix="/categories",
    dependencies=[Depends(get_user_session_completed)],
    responses={**get_user_session_completed_responses},
)


@router.get(
    "",
    summary="Get a list of all categories",
    operation_id="registryCategories",
)
def categories(
    session: Annotated[Session, Depends(get_session)],
) -> Sequence[Category]:
    return session.exec(select(Category)).all()
