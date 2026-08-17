import uuid
from typing import List, Tuple, Optional
import pyotp
import qrcode
import io
import base64
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from core.config.settings import settings
from core.security.crypto import crypto_service, password_service
from core.exceptions.base import MfaInvalidCodeException, AioAuthException
from infrastructure.database.models import MfaCredential, MfaRecoveryCode, User


class MfaService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def setup_mfa(self, user: User) -> Tuple[str, str, str]:
        """
        Initiate MFA setup:
        Generates Base32 TOTP secret, encrypts it with AES-256-GCM for storage,
        and produces a QR code data URI.
        Returns: (raw_secret, provisioning_uri, qr_code_base64)
        """
        raw_secret = pyotp.random_base32()
        encrypted_secret = crypto_service.encrypt_secret(raw_secret)

        # Check existing credential
        stmt = select(MfaCredential).where(MfaCredential.user_id == user.id)
        res = await self.db.execute(stmt)
        cred = res.scalar_one_or_none()

        if cred:
            cred.secret_encrypted = encrypted_secret
            cred.is_enabled = False
        else:
            cred = MfaCredential(
                user_id=user.id,
                secret_encrypted=encrypted_secret,
                is_enabled=False
            )
            self.db.add(cred)

        await self.db.flush()

        totp = pyotp.TOTP(raw_secret)
        provisioning_uri = totp.provisioning_uri(
            name=user.email,
            issuer_name=settings.APP_NAME
        )

        # Generate QR code image base64
        img = qrcode.make(provisioning_uri)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        qr_b64 = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")

        return raw_secret, provisioning_uri, qr_b64

    async def confirm_mfa_setup(self, user: User, code: str) -> List[str]:
        """
        Verify TOTP code to complete setup.
        Activates MFA and generates 10 backup recovery codes.
        """
        stmt = select(MfaCredential).where(MfaCredential.user_id == user.id)
        res = await self.db.execute(stmt)
        cred = res.scalar_one_or_none()

        if not cred:
            raise AioAuthException(code="MFA_NOT_INITIALIZED", message="MFA setup has not been started")

        decrypted_secret = crypto_service.decrypt_secret(cred.secret_encrypted)
        totp = pyotp.TOTP(decrypted_secret)

        if not totp.verify(code):
            raise MfaInvalidCodeException("Invalid TOTP verification code")

        cred.is_enabled = True
        user.mfa_enabled = True

        # Generate 10 recovery codes
        raw_recovery_codes = [crypto_service.generate_hex(5) for _ in range(10)]
        
        # Clear old codes
        await self.db.execute(delete(MfaRecoveryCode).where(MfaRecoveryCode.user_id == user.id))

        for raw_code in raw_recovery_codes:
            code_hash = password_service.hash_password(raw_code)
            rec = MfaRecoveryCode(
                user_id=user.id,
                code_hash=code_hash,
                is_used=False
            )
            self.db.add(rec)

        await self.db.flush()
        return raw_recovery_codes

    async def verify_totp(self, user_id: uuid.UUID, code: str) -> bool:
        """Verify TOTP code for a user."""
        stmt = select(MfaCredential).where(MfaCredential.user_id == user_id, MfaCredential.is_enabled.is_(True))
        res = await self.db.execute(stmt)
        cred = res.scalar_one_or_none()

        if not cred:
            return False

        decrypted_secret = crypto_service.decrypt_secret(cred.secret_encrypted)
        totp = pyotp.TOTP(decrypted_secret)
        return totp.verify(code)

    async def verify_recovery_code(self, user_id: uuid.UUID, recovery_code: str) -> bool:
        """Verify and invalidate a single-use recovery code."""
        stmt = select(MfaRecoveryCode).where(
            MfaRecoveryCode.user_id == user_id,
            MfaRecoveryCode.is_used.is_(False)
        )
        res = await self.db.execute(stmt)
        codes = res.scalars().all()

        for rec_code in codes:
            if password_service.verify_password(rec_code.code_hash, recovery_code):
                rec_code.is_used = True
                await self.db.flush()
                return True
        return False

    async def disable_mfa(self, user: User):
        """Disable MFA for user."""
        user.mfa_enabled = False
        stmt = select(MfaCredential).where(MfaCredential.user_id == user.id)
        res = await self.db.execute(stmt)
        cred = res.scalar_one_or_none()
        if cred:
            cred.is_enabled = False
        await self.db.execute(delete(MfaRecoveryCode).where(MfaRecoveryCode.user_id == user.id))
        await self.db.flush()
