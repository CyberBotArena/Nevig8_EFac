
from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from fastapi.security import OAuth2PasswordRequestForm

from sqlalchemy.orm import Session

from app.database import get_db

from app.models import User

from app.schemas.auth import (
    TokenResponse,
    UserResponse
)

from app.services.auth_service import (
    AuthService,
    AuthenticationError
)

from app.api.dependencies import (
    get_current_user,
    require_admin
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    try:

        return AuthService(db).authenticate(
            email=form.username,
            password=form.password
        )

    except AuthenticationError as error:

        raise HTTPException(
            status_code=401,
            detail=str(error),
            headers={
                "WWW-Authenticate": "Bearer"
            }
        ) from error


@router.get(
    "/me",
    response_model=UserResponse
)
def get_my_account(
    current_user: User = Depends(get_current_user)
):

    return current_user


@router.get("/admin-check")
def check_admin_access(
    current_user: User = Depends(require_admin)
):

    return {
        "authorized": True,
        "message": "Administrator access granted",
        "user_id": current_user.id
    }
