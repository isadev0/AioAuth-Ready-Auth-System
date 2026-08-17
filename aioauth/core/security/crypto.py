import base64
import hashlib
import os
import secrets
from typing import Tuple
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from core.config.settings import settings


class PasswordService:
    def __init__(self):
        self._ph = PasswordHasher(
            time_cost=settings.ARGON2_TIME_COST,
            memory_cost=settings.ARGON2_MEMORY_COST,
            parallelism=settings.ARGON2_PARALLELISM,
            hash_len=32,
            salt_len=16
        )

    def hash_password(self, password: str) -> str:
        """Hash a plaintext password using Argon2id."""
        return self._ph.hash(password)

    def verify_password(self, password_hash: str, password: str) -> bool:
        """Verify a plaintext password against an Argon2id hash in constant time."""
        try:
            return self._ph.verify(password_hash, password)
        except (VerifyMismatchError, VerificationError):
            return False
        except Exception:
            return False

    def needs_rehash(self, password_hash: str) -> bool:
        """Check if password hash needs rehash due to policy updates."""
        try:
            return self._ph.check_needs_rehash(password_hash)
        except Exception:
            return False


class CryptoService:
    @staticmethod
    def hash_token(token: str) -> str:
        """Hash token using SHA-256 for secure storage (session token, API key, reset token)."""
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    @staticmethod
    def generate_token(length: int = 32) -> str:
        """Generate cryptographically secure random token string."""
        return secrets.token_urlsafe(length)

    @staticmethod
    def generate_hex(length: int = 32) -> str:
        """Generate cryptographically secure hex string."""
        return secrets.token_hex(length)

    @staticmethod
    def constant_time_compare(val1: str, val2: str) -> bool:
        """Constant time comparison to prevent timing attacks."""
        return secrets.compare_digest(val1.encode("utf-8"), val2.encode("utf-8"))

    @staticmethod
    def _get_aes_key() -> bytes:
        raw = settings.ENCRYPTION_KEY.encode("utf-8")
        # Ensure 32 bytes key for AES-256
        return hashlib.sha256(raw).digest()

    @classmethod
    def encrypt_secret(cls, plaintext: str) -> str:
        """Encrypt sensitive string (e.g. MFA secret) using AES-256-GCM."""
        key = cls._get_aes_key()
        aesgcm = AESGCM(key)
        nonce = os.urandom(12)  # 96-bit nonce
        ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
        combined = nonce + ciphertext
        return base64.b64encode(combined).decode("utf-8")

    @classmethod
    def decrypt_secret(cls, encrypted_b64: str) -> str:
        """Decrypt AES-256-GCM encrypted string."""
        key = cls._get_aes_key()
        aesgcm = AESGCM(key)
        data = base64.b64decode(encrypted_b64.encode("utf-8"))
        nonce = data[:12]
        ciphertext = data[12:]
        decrypted = aesgcm.decrypt(nonce, ciphertext, None)
        return decrypted.decode("utf-8")


password_service = PasswordService()
crypto_service = CryptoService()
