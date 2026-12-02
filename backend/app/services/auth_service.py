
import secrets

from sqlalchemy.orm import Session

from app.core.config import settings

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)

from app.repositories.user_repository import (
    UserRepository
)

from app.schemas.auth import TokenResponse


DUMMY_PASSWORD_HASH = hash_password(
    secrets.token_urlsafe(32)
)


class AuthenticationError(Exception):
    pass


class AuthService:

    def __init__(self, db: Session):

        self.users = UserRepository(db)

    def authenticate(
        self,
        email: str,
        password: str
    ) -> TokenResponse:

        user = self.users.get_by_email(email)

        if user is None:

            verify_password(
                password,
                DUMMY_PASSWORD_HASH
            )

            raise AuthenticationError(
                "Invalid email or password"
            )

        password_valid = verify_password(
            password,
            user.password_hash
        )

        if not password_valid or not user.is_active:

            raise AuthenticationError(
                "Invalid email or password"
            )

        token = create_access_token(user.id)

        return TokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in=(
                settings.ACCESS_TOKEN_EXPIRE_MINUTES
                * 60
            )
        )
