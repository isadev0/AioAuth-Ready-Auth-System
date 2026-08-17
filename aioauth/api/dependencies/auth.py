import uuid
from typing import Callable, Optional
from fastapi import Depends, Header, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from core.security.jwt import jwt_service
from core.exceptions.base import InvalidTokenException, PermissionDeniedException, AccountInactiveException
from infrastructure.database.connection import get_db
from infrastructure.database.models import User, Session
from identity.credentials.api_key_service import ApiKeyService
from authorization.roles.service import RbacService

security_bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_bearer),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Extract and validate JWT Bearer token & verify active session."""
    if not credentials:
        raise InvalidTokenException("Missing authorization bearer token")

    token = credentials.credentials
    payload = jwt_service.decode_access_token(token)

    user_id_str = payload.get("sub")
    session_id_str = payload.get("session_id")

    if not user_id_str or not session_id_str:
        raise InvalidTokenException("Invalid token claims")

    user_id = uuid.UUID(user_id_str)
    session_id = uuid.UUID(session_id_str)

    # Check active session in DB
    stmt_sess = select(Session).where(
        Session.id == session_id,
        Session.user_id == user_id,
        Session.revoked_at.is_(None)
    )
    res_sess = await db.execute(stmt_sess)
    session = res_sess.scalar_one_or_none()

    if not session:
        raise InvalidTokenException("Session has been revoked or expired")

    # Fetch User
    stmt_u = select(User).where(User.id == user_id, User.deleted_at.is_(None))
    res_u = await db.execute(stmt_u)
    user = res_u.scalar_one_or_none()

    if not user:
        raise InvalidTokenException("User account not found")

    if not user.is_active or user.is_locked:
        raise AccountInactiveException("Account is disabled or locked")

    return user


def require_permission(permission_code: str) -> Callable:
    """FastAPI Dependency factory for enforcing granular permission control."""
    async def permission_dependency(
        user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
    ):
        rbac = RbacService(db)
        has_perm = await rbac.user_has_permission(user, permission_code)
        if not has_perm:
            raise PermissionDeniedException(f"Missing required permission: '{permission_code}'")
        return user
    return permission_dependency


async def get_api_key_user(
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Authenticate API request using X-API-Key header."""
    if not x_api_key:
        raise InvalidTokenException("Missing X-API-Key header")
    service = ApiKeyService(db)
    return await service.authenticate_api_key(x_api_key)
