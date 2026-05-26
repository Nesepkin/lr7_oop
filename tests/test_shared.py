import os

import pytest

from domain.errors import AuthError, NotFoundError
from infrastructure.security import (
    decode_access_token,
    encode_access_token,
    hash_password,
    verify_password,
)


def test_hash_and_verify_password_roundtrip():
    h = hash_password("s3cret!")
    assert h != "s3cret!"
    assert verify_password("s3cret!", h) is True
    assert verify_password("wrong", h) is False


def test_verify_password_handles_invalid_hash():
    assert verify_password("anything", "not-a-bcrypt-hash") is False


def test_jwt_roundtrip_returns_user_id():
    os.environ["JWT_SECRET"] = "test-secret"
    token = encode_access_token(42)
    assert decode_access_token(token) == 42


def test_jwt_invalid_token_raises_auth_error():
    os.environ["JWT_SECRET"] = "test-secret"
    with pytest.raises(AuthError):
        decode_access_token("garbage.token.value")


def test_jwt_wrong_secret_raises_auth_error():
    os.environ["JWT_SECRET"] = "secret-a"
    token = encode_access_token(7)
    os.environ["JWT_SECRET"] = "secret-b"
    with pytest.raises(AuthError):
        decode_access_token(token)


def test_app_error_status_codes_match_semantics():
    assert NotFoundError().status_code == 404
    assert AuthError().status_code == 401
