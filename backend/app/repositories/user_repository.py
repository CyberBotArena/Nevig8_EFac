
from sqlalchemy import select, func

from sqlalchemy.orm import Session

from app.models import User


class UserRepository:

    def __init__(self, db: Session):

        self.db = db

    def get_by_email(
        self,
        email: str
    ) -> User | None:

        statement = (
            select(User)
            .where(
                func.lower(User.email)
                == email.strip().lower()
            )
        )

        return self.db.scalar(statement)

    def get_by_id(
        self,
        user_id: int
    ) -> User | None:

        return self.db.get(User, user_id)
