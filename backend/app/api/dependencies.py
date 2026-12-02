
from fastapi import Depends, HTTPException

from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.orm import Session

from app.database import get_db

from app.models import User

from app.core.security import decode_access_token

from app.repositories.user_repository import (
    UserRepository
)


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login"
)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:

    credentials_error = HTTPException(
        status_code=401,
        detail="Invalid or expired credentials",
        headers={
            "WWW-Authenticate": "Bearer"
        }
    )

    try:

        user_id = decode_access_token(token)

    except ValueError:

        raise credentials_error

    user = UserRepository(db).get_by_id(user_id)

    if user is None or not user.is_active:

        raise credentials_error

    return user


def require_admin(
    current_user: User = Depends(get_current_user)
) -> User:

    if current_user.role != "admin":

        raise HTTPException(
            status_code=403,
            detail="Administrator access required"
        )

    return current_user
