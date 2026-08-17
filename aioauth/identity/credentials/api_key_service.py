import uuid
from datetime import datetime, timezone
from typing import List, Optional, Tuple
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from core.security.crypto import crypto_service
from core.exceptions.base import InvalidTokenException
from infrastructure.database.models import ApiKey, User


class ApiKeyService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_api_key(self, user_id: uuid.UUID, name: str, expires_in_days: Optional[int] = None) -> Tuple[str, ApiKey]:
        """
        Generate a new API key.
        Returns: (raw_key_secret_shown_once, api_key_model)
        """
        prefix = "aio_live_"
        raw_secret = crypto_service.generate_token(32)
        full_key = f"{prefix}{raw_secret}"
        key_hash = crypto_service.hash_token(full_key)

        expires_at = None
        if expires_in_days:
            expires_at = datetime.now(timezone.utc) + timedelta(days=expires_in_days)

        api_key = ApiKey(
            user_id=user_id,
            name=name,
            prefix=prefix + raw_secret[:4],
            key_hash=key_hash,
            expires_at=expires_at
        )
        self.db.add(api_key)
        await self.db.flush()

        return full_key, api_key

    async def authenticate_api_key(self, full_key: str) -> User:
        """Authenticate an incoming API key."""
        key_hash = crypto_service.hash_token(full_key)
        stmt = select(ApiKey).where(
            ApiKey.key_hash == key_hash,
            ApiKey.revoked_at.is_(None)
        )
        res = await self.db.execute(stmt)
        api_key = res.scalar_one_or_none()

        if not api_key:
            raise InvalidTokenException("Invalid or revoked API key")

        if api_key.expires_at and api_key.expires_at < datetime.now(timezone.utc):
            raise InvalidTokenException("API key has expired")

        # Update last used timestamp
        api_key.last_used_at = datetime.now(timezone.utc)
        await self.db.flush()

        # Fetch associated user
        stmt_u = select(User).where(User.id == api_key.user_id)
        res_u = await self.db.execute(stmt_u)
        user = res_u.scalar_one_or_none()

        if not user or not user.is_active or user.is_locked:
            raise InvalidTokenException("User associated with API key is inactive or locked")

        return user

    async def list_user_keys(self, user_id: uuid.UUID) -> List[ApiKey]:
        stmt = select(ApiKey).where(ApiKey.user_id == user_id, ApiKey.revoked_at.is_(None)).order_by(ApiKey.created_at.desc())
        res = await self.db.execute(stmt)
        return list(res.scalars().all())

    async def revoke_api_key(self, api_key_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        stmt = select(ApiKey).where(ApiKey.id == api_key_id, ApiKey.user_id == user_id)
        res = await self.db.execute(stmt)
        api_key = res.scalar_one_or_none()
        if not api_key:
            return False
        api_key.revoked_at = datetime.now(timezone.utc)
        await self.db.flush()
        return True
