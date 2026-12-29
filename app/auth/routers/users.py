from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlmodel import Session, select

from app.auth.dependencies.session import (
    get_user_session_completed,
    get_user_session_completed_responses,
)
from app.auth.models.user import (
    User,
    UserCreate,
    UserRead,
)
from app.auth.models.usersession import UserSession
from app.common.database import (
    get_or_404,
    get_or_404_responses,
)
from app.database import get_session

router = APIRouter(
    prefix="/users",
    dependencies=[Depends(get_user_session_completed)],
    responses={**get_user_session_completed_responses},
)


@router.get(
    "",
    summary="Get a list of all users",
    operation_id="authUsers",
)
def users(
    session: Annotated[Session, Depends(get_session)],
) -> Sequence[UserRead]:
    return session.exec(select(User)).all()


@router.get(
    "/me",
    summary="Get the current user's information",
    operation_id="authUsersMe",
)
def users_me(
    user_session: Annotated[UserSession, Depends(get_user_session_completed)],
) -> UserRead:
    return UserRead.model_validate(user_session.user)


@router.get(
    "/{user_id}",
    summary="Get a specific user's information",
    responses={**get_or_404_responses},
    operation_id="authUsersById",
)
def users_by_id(
    user_id: int,
    session: Annotated[Session, Depends(get_session)],
) -> UserRead:
    return UserRead.model_validate(
        get_or_404(session.get(User, user_id)),
    )


@router.post(
    "",
    summary="Create a new user",
    operation_id="authUsersCreate",
)
def users_create(
    body: UserCreate,
    session: Annotated[Session, Depends(get_session)],
) -> UserRead:
    user = User.model_validate(body)
    user.set_password(body.password)
    session.add(user)
    session.commit()
    return UserRead.model_validate(user)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a specific user",
    responses={**get_or_404_responses},
    operation_id="authUsersByIdDelete",
)
def users_by_id_delete(
    user_id: int,
    session: Annotated[Session, Depends(get_session)],
) -> None:
    user = get_or_404(
        session.exec(
            select(User).where(User.id == user_id).with_for_update(),
        ).one_or_none(),
    )
    session.delete(user)
    session.commit()
