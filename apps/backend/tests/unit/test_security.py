import pytest
from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
)


def test_password_hash_and_verify():
    password = "SecurePass123"
    hashed = get_password_hash(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("WrongPass", hashed)


def test_create_and_decode_access_token():
    token = create_access_token("42", {"role": "admin"})
    payload = decode_token(token)
    assert payload is not None
    assert payload["sub"] == "42"
    assert payload["type"] == "access"
    assert payload["role"] == "admin"


def test_create_and_decode_refresh_token():
    token = create_refresh_token("99")
    payload = decode_token(token)
    assert payload is not None
    assert payload["sub"] == "99"
    assert payload["type"] == "refresh"


def test_invalid_token_returns_none():
    result = decode_token("not.a.valid.token")
    assert result is None
