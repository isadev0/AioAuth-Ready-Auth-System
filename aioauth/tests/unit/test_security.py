import pytest
from core.security.crypto import password_service, crypto_service
from core.security.jwt import jwt_service
from core.exceptions.base import InvalidTokenException


def test_argon2id_password_hashing():
    raw_password = "SuperSecretPassword123!"
    hashed = password_service.hash_password(raw_password)

    assert hashed.startswith("$argon2id$")
    assert password_service.verify_password(hashed, raw_password) is True
    assert password_service.verify_password(hashed, "WrongPassword") is False


def test_aes_gcm_secret_encryption():
    secret = "JBSWY3DPEHPK3PXP"  # TOTP Secret
    encrypted = crypto_service.encrypt_secret(secret)

    assert encrypted != secret
    decrypted = crypto_service.decrypt_secret(encrypted)
    assert decrypted == secret


def test_jwt_issuance_and_decoding():
    user_id = "7f9a2b8e-4c3d-4e5f-9a1b-2c3d4e5f6a7b"
    session_id = "11111111-2222-3333-4444-555555555555"

    token = jwt_service.create_access_token(user_id=user_id, session_id=session_id)
    assert isinstance(token, str)

    payload = jwt_service.decode_access_token(token)
    assert payload["sub"] == user_id
    assert payload["session_id"] == session_id
    assert payload["token_type"] == "access"


def test_jwt_tampered_token_rejected():
    user_id = "7f9a2b8e-4c3d-4e5f-9a1b-2c3d4e5f6a7b"
    session_id = "11111111-2222-3333-4444-555555555555"
    token = jwt_service.create_access_token(user_id=user_id, session_id=session_id)

    tampered_token = token[:-5] + "XXXXX"
    with pytest.raises(InvalidTokenException):
        jwt_service.decode_access_token(tampered_token)
