
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from fastapi.testclient import TestClient

from app.main import app

from app.database import get_db

from app.core.security import (
    hash_password,
    create_access_token
)


TEST_PASSWORD = "ExampleTestPassword123!"


@pytest.fixture
def client_and_db():

    db = Mock()

    def override_get_db():

        yield db

    app.dependency_overrides[get_db] = (
        override_get_db
    )

    try:

        with TestClient(app) as client:

            yield client, db

    finally:

        app.dependency_overrides.pop(
            get_db, None
        )


@pytest.fixture
def admin_user():

    return SimpleNamespace(
        id=1,
        full_name="Test Administrator",
        email="admin@example.com",
        password_hash=hash_password(TEST_PASSWORD),
        role="admin",
        is_active=True
    )


def test_successful_login(
    client_and_db,
    admin_user
):

    client, db = client_and_db

    db.scalar.return_value = admin_user

    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": admin_user.email,
            "password": TEST_PASSWORD
        }
    )

    assert response.status_code == 200

    assert "access_token" in response.json()

    assert response.json()["token_type"] == "bearer"


def test_wrong_login_password(
    client_and_db,
    admin_user
):

    client, db = client_and_db

    db.scalar.return_value = admin_user

    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": admin_user.email,
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 401


def test_unknown_email(client_and_db):

    client, db = client_and_db

    db.scalar.return_value = None

    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "unknown@example.com",
            "password": TEST_PASSWORD
        }
    )

    assert response.status_code == 401


def test_missing_token(client_and_db):

    client, db = client_and_db

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_invalid_token(client_and_db):

    client, db = client_and_db

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": "Bearer invalid"
        }
    )

    assert response.status_code == 401


def test_current_user(
    client_and_db,
    admin_user
):

    client, db = client_and_db

    db.get.return_value = admin_user

    token = create_access_token(admin_user.id)

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200

    assert response.json()["role"] == "admin"

    assert "password_hash" not in response.json()


def test_admin_access(
    client_and_db,
    admin_user
):

    client, db = client_and_db

    db.get.return_value = admin_user

    token = create_access_token(admin_user.id)

    response = client.get(
        "/api/v1/auth/admin-check",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200

    assert response.json()["authorized"] is True


def test_regular_user_denied(
    client_and_db,
    admin_user
):

    client, db = client_and_db

    admin_user.role = "user"

    db.get.return_value = admin_user

    token = create_access_token(admin_user.id)

    response = client.get(
        "/api/v1/auth/admin-check",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 403


def test_inactive_account_denied(
    client_and_db,
    admin_user
):

    client, db = client_and_db

    admin_user.is_active = False

    db.get.return_value = admin_user

    token = create_access_token(admin_user.id)

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401


def test_inactive_account_login(
    client_and_db,
    admin_user
):

    client, db = client_and_db

    admin_user.is_active = False

    db.scalar.return_value = admin_user

    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": admin_user.email,
            "password": TEST_PASSWORD
        }
    )

    assert response.status_code == 401
