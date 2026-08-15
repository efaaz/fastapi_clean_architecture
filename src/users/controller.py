from fastapi import APIRouter, status

from ..auth.service import CurrentUser
from ..database.core import DbSession
from . import models, service

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.get("/me", response_model=models.UserResponse)
def get_current_user(current_user: CurrentUser, db: DbSession):
    user_id = current_user.get_uuid()
    if user_id is None:
        raise ValueError("User ID cannot be None")
    return service.get_user_by_id(db, user_id)


@router.put("/change-password", status_code=status.HTTP_200_OK)
def change_password(
    password_change: models.PasswordChange,
    db: DbSession,
    current_user: CurrentUser
):
    user_id = current_user.get_uuid()
    if user_id is None:
        raise ValueError("User ID cannot be None")
    service.change_password(db, user_id, password_change)
