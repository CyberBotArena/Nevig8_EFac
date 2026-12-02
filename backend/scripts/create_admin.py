
from getpass import getpass

from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal

from app.models import User

from app.core.security import hash_password

from app.repositories.user_repository import (
    UserRepository
)


def create_admin():

    print("Navig8 EFac - Administrator Setup")
    print("=" * 40)

    full_name = input(
        "Full name: "
    ).strip()

    email = input(
        "Email: "
    ).strip().lower()

    if not full_name or len(full_name) > 150:

        print("Invalid full name")
        return

    if (
        "@" not in email
        or len(email) > 255
    ):

        print("Invalid email address")
        return

    password = getpass("Password: ")

    confirmation = getpass(
        "Confirm password: "
    )

    if password != confirmation:

        print("Passwords do not match")
        return

    if len(password) < 15:

        print(
            "Password must contain at least "
            "15 characters"
        )

        return

    with SessionLocal() as db:

        repository = UserRepository(db)

        if repository.get_by_email(email):

            print("Email is already registered")
            return

        admin = User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            role="admin",
            is_active=True
        )

        db.add(admin)

        try:

            db.commit()

        except IntegrityError:

            db.rollback()

            print("Could not create administrator")
            return

        print("\nAdministrator created successfully")
        print("User ID:", admin.id)
        print("Email:", admin.email)
        print("Role:", admin.role)


if __name__ == "__main__":

    create_admin()
