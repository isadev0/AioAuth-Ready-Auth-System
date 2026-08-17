import uuid
from datetime import datetime, timedelta, timezone
from typing import List, Optional, Tuple
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from core.config.settings import settings
from core.security.crypto import crypto_service
from core.security.jwt import jwt_service
from core.exceptions.base import InvalidTokenException, TokenReuseDetectedException
from infrastructure.database.models import Session, RefreshToken


class SessionService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_session(
        self,
        user_id: uuid.UUID,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        device_name: Optional[str] = None
    ) -> Tuple[Session, str, str]:
        """Create a new session, issue Access Token & Refresh Token under a new family_id."""
        raw_session_token = crypto_service.generate_token(32)
        session_token_hash = crypto_service.hash_token(raw_session_token)

        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

        session = Session(
            user_id=user_id,
            session_token_hash=session_token_hash,
            ip_address=ip_address,
            user_agent=user_agent,
            device_name=device_name or "Unknown Device",
            expires_at=expires_at,
            last_seen_at=now
        )
        self.db.add(session)
        await self.db.flush()

        # Access Token
        access_token = jwt_service.create_access_token(
            user_id=str(user_id),
            session_id=str(session.id)
        )

        # Refresh Token with Family ID
        raw_refresh_token, _ = await self._issue_refresh_token(
            user_id=user_id,
            session_id=session.id,
            family_id=uuid.uuid4()
        )

        return session, access_token, raw_refresh_token

    async def _issue_refresh_token(
        self,
        user_id: uuid.UUID,
        session_id: uuid.UUID,
        family_id: uuid.UUID
    ) -> Tuple[str, RefreshToken]:
        raw_token = crypto_service.generate_token(48)
        token_hash = crypto_service.hash_token(raw_token)

        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

        refresh_token = RefreshToken(
            user_id=user_id,
            session_id=session_id,
            family_id=family_id,
            token_hash=token_hash,
            is_used=False,
            is_revoked=False,
            expires_at=expires_at
        )
        self.db.add(refresh_token)
        await self.db.flush()
        return raw_token, refresh_token

    async def rotate_refresh_token(self, raw_refresh_token: str) -> Tuple[str, str]:
        """
        Refresh Token Rotation with Reuse Detection:
        If token is already used -> REUSE DETECTED! Revoke entire family & throw exception.
        If valid -> mark used, issue new refresh token in same family, return new access & refresh tokens.
        """
        token_hash = crypto_service.hash_token(raw_refresh_token)
        stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        res = await self.db.execute(stmt)
        token_entry = res.scalar_one_or_none()

        if not token_entry:
            raise InvalidTokenException("Invalid refresh token")

        # REUSE DETECTION logic
        if token_entry.is_used or token_entry.is_revoked:
            # Revoke entire token family!
            await self.revoke_token_family(token_entry.family_id)
            raise TokenReuseDetectedException("Security Warning: Revoked refresh token reuse detected! All family sessions terminated.")

        if token_entry.expires_at < datetime.now(timezone.utc):
            token_entry.is_revoked = True
            await self.db.flush()
            raise InvalidTokenException("Refresh token has expired")

        # Check session status
        stmt_session = select(Session).where(Session.id == token_entry.session_id)
        res_sess = await self.db.execute(stmt_session)
        session = res_sess.scalar_one_or_none()

        if not session or session.revoked_at or session.expires_at < datetime.now(timezone.utc):
            raise InvalidTokenException("Session is invalid or revoked")

        # Mark current refresh token as used
        token_entry.is_used = True

        # Update session activity timestamp
        session.last_seen_at = datetime.now(timezone.utc)

        # Issue new Access Token & new Refresh Token in same family
        new_access_token = jwt_service.create_access_token(
            user_id=str(token_entry.user_id),
            session_id=str(session.id)
        )
        new_raw_refresh, _ = await self._issue_refresh_token(
            user_id=token_entry.user_id,
            session_id=session.id,
            family_id=token_entry.family_id
        )

        return new_access_token, new_raw_refresh

    async def revoke_token_family(self, family_id: uuid.UUID):
        """Revoke all refresh tokens in a family."""
        stmt = update(RefreshToken).where(RefreshToken.family_id == family_id).values(is_revoked=True)
        await self.db.execute(stmt)

    async def revoke_session(self, session_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        """Revoke a specific session for a user."""
        stmt = select(Session).where(Session.id == session_id, Session.user_id == user_id)
        res = await self.db.execute(stmt)
        session = res.scalar_one_or_none()

        if not session:
            return False

        session.revoked_at = datetime.now(timezone.utc)
        # Revoke associated refresh tokens
        stmt_ref = update(RefreshToken).where(RefreshToken.session_id == session_id).values(is_revoked=True)
        await self.db.execute(stmt_ref)
        return True

    async def revoke_all_user_sessions(self, user_id: uuid.UUID, except_session_id: Optional[uuid.UUID] = None):
        """Revoke all active sessions for user (Global Logout)."""
        now = datetime.now(timezone.utc)
        q = update(Session).where(Session.user_id == user_id, Session.revoked_at.is_(None))
        if except_session_id:
            q = q.where(Session.id != except_session_id)
        await self.db.execute(q.values(revoked_at=now))

        q_ref = update(RefreshToken).where(RefreshToken.user_id == user_id)
        await self.db.execute(q_ref.values(is_revoked=True))

    async def get_active_user_sessions(self, user_id: uuid.UUID) -> List[Session]:
        stmt = select(Session).where(
            Session.user_id == user_id,
            Session.revoked_at.is_(None),
            Session.expires_at > datetime.now(timezone.utc)
        ).order_by(Session.last_seen_at.desc())
        res = await self.db.execute(stmt)
        return list(res.scalars().all())
