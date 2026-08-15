import logging
from datetime import UTC, datetime, timedelta
from typing import Annotated
from uuid import UUID, uuid4
from ..config.settings import settings

import jwt
from dotenv import load_dotenv
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jwt import PyJWTError
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from src.entities.user import User

from ..exceptions import AuthenticationError
from . import models

load_dotenv()

logger = logging.getLogger(__name__)


oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return bcrypt_context.hash(password)


def authenticate_user(
    email: str,
    password: str,
    db: Session,
) -> User | None:
    user = db.query(User).filter(User.email == email).first()

    if user is None or not verify_password(password, user.password_hash):
        logger.warning("Failed authentication attempt for email: %s", email)
        return None

    return user


def create_access_token(
    email: str,
    user_id: UUID,
    expires_delta: timedelta,
) -> str:
    payload = {
        "sub": email,
        "id": str(user_id),
        "exp": datetime.now(UTC) + expires_delta,
    }

    return jwt.encode(
        payload,
        settings.secret_key,
        algorithm=settings.algorithm,
    )


def verify_token(token: str) -> models.TokenData:
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
        )

        user_id = payload.get("id")

        if not isinstance(user_id, str):
            raise AuthenticationError()

        return models.TokenData(user_id=user_id)

    except PyJWTError as e:
        logger.warning("Token verification failed: %s", e)
        raise AuthenticationError() from e


def register_user(
    db: Session,
    register_user_request: models.RegisterUserRequest,
) -> None:
    try:
        create_user_model = User(
            id=uuid4(),
            email=register_user_request.email,
            first_name=register_user_request.first_name,
            last_name=register_user_request.last_name,
            password_hash=get_password_hash(register_user_request.password),
        )

        db.add(create_user_model)
        db.commit()

    except Exception:
        db.rollback()

        logger.exception(
            "Failed to register user: %s",
            register_user_request.email,
        )

        raise


def get_current_user(
    token: Annotated[str, Depends(oauth2_bearer)],
) -> models.TokenData:
    return verify_token(token)


CurrentUser = Annotated[
    models.TokenData,
    Depends(get_current_user),
]


def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Session,
) -> models.Token:
    user = authenticate_user(
        form_data.username,
        form_data.password,
        db,
    )

    if user is None:
        raise AuthenticationError()

    token = create_access_token(
        user.email,
        user.id,
        timedelta(minutes=settings.access_token_expire_minutes),
    )

    return models.Token(
        access_token=token,
        token_type="bearer",
    )
