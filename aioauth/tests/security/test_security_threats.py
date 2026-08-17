import pytest
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database.models import User, Session, RefreshToken
from authentication.sessions.service import SessionService
from core.exceptions.base import TokenReuseDetectedException, InvalidTokenException
from core.security.crypto import crypto_service, password_service


@pytest.mark.asyncio
async def test_refresh_token_family_rotation_and_reuse_detection(async_db: AsyncSession):
    # Setup test user
    pwd_hash = password_service.hash_password("TestPassword123!")
    user = User(
        email="security_test@aioauth.dev",
        username="sec_test",
        password_hash=pwd_hash,
        is_active=True
    )
    async_db.add(user)
    await async_db.flush()

    session_svc = SessionService(async_db)

    # 1. Create Session
    session, access_1, refresh_1 = await session_svc.create_session(user_id=user.id)

    # 2. Legitimate Refresh -> Issues new token, marks refresh_1 as used
    access_2, refresh_2 = await session_svc.rotate_refresh_token(refresh_1)
    assert access_2 != access_1
    assert refresh_2 != refresh_1

    # 3. Malicious Re-use of Refresh_1 -> MUST trigger TokenReuseDetectedException & revoke family!
    with pytest.raises(TokenReuseDetectedException):
        await session_svc.rotate_refresh_token(refresh_1)

    # 4. Attempting to use refresh_2 must now fail because family was revoked!
    with pytest.raises(TokenReuseDetectedException):
        await session_svc.rotate_refresh_token(refresh_2)
