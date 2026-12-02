
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.core.config import settings

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)


def test_password_hashing():

    password = "ExampleTestPassword123!"

    hashed = hash_password(password)

    assert hashed != password

    assert hashed.startswith("$argon2id$")


def test_correct_password():

    password = "ExampleTestPassword123!"

    hashed = hash_password(password)

    assert verify_password(password, hashed)


def test_wrong_password():

    hashed = hash_password(
        "ExampleTestPassword123!"
    )

    assert not verify_password(
        "IncorrectPassword",
        hashed
    )


def test_password_random_salt():

    password = "ExampleTestPassword123!"

    first = hash_password(password)

    second = hash_password(password)

    assert first != second


def test_valid_access_token():

    token = create_access_token(123)

    assert decode_access_token(token) == 123


def test_invalid_access_token():

    with pytest.raises(ValueError):

        decode_access_token("invalid-token")


def test_expired_access_token():

    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": "123",
            "iat": now - timedelta(minutes=10),
            "exp": now - timedelta(minutes=1),
            "type": "access"
        },
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

    with pytest.raises(ValueError):

        decode_access_token(token)


def test_wrong_signature():

    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": "123",
            "iat": now,
            "exp": now + timedelta(minutes=10),
            "type": "access"
        },
        "different-test-secret-key-1234567890",
        algorithm=settings.JWT_ALGORITHM
    )

    with pytest.raises(ValueError):

        decode_access_token(token)


def test_wrong_token_type():

    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": "123",
            "iat": now,
            "exp": now + timedelta(minutes=10),
            "type": "refresh"
        },
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

    with pytest.raises(ValueError):

        decode_access_token(token)
