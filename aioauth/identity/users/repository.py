import uuid
from datetime import datetime, timezone
from typing import Optional, List
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from infrastructure.database.models import User, Session, RefreshToken, Role, Permission


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        stmt = select(User).where(User.id == user_id, User.deleted_at.is_(None)).options(selectinload(User.roles))
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[User]:
        normalized_email = email.strip().lower()
        stmt = select(User).where(User.email == normalized_email, User.deleted_at.is_(None)).options(selectinload(User.roles))
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def get_by_username(self, username: str) -> Optional[User]:
        normalized_username = username.strip().lower()
        stmt = select(User).where(User.username == normalized_username, User.deleted_at.is_(None)).options(selectinload(User.roles))
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def get_by_identifier(self, identifier: str) -> Optional[User]:
        """Find user by email OR username."""
        clean = identifier.strip().lower()
        stmt = select(User).where(
            ((User.email == clean) | (User.username == clean)),
            User.deleted_at.is_(None)
        ).options(selectinload(User.roles))
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def create_user(self, user: User) -> User:
        self.db.add(user)
        await self.db.flush()
        return user

    async def update_failed_login(self, user: User, max_attempts: int, lockout_minutes: int):
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= max_attempts:
            user.is_locked = True
            user.locked_until = datetime.now(timezone.utc) + timedelta(minutes=lockout_minutes)
        await self.db.flush()

    async def reset_failed_login(self, user: User, ip_address: Optional[str] = None):
        user.failed_login_attempts = 0
        user.is_locked = False
        user.locked_until = None
        user.last_login_at = datetime.now(timezone.utc)
        if ip_address:
            user.last_login_ip = ip_address
        await self.db.flush()
