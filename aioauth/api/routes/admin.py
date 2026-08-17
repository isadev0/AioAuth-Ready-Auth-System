import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from infrastructure.database.connection import get_db
from infrastructure.database.models import User, AuditLog, SecurityEvent
from admin.security.service import SecurityLogService
from core.exceptions.base import InvalidTokenException, PermissionDeniedException
from api.schemas.user import UserProfileResponse
from api.schemas.admin import AuditLogResponse, SecurityEventResponse, AdminUpdateUserRequest
from api.dependencies.auth import require_permission, get_current_user

router = APIRouter(prefix="/admin", tags=["Admin Management"])


@router.get("/users", response_model=List[UserProfileResponse])
async def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    admin_user: User = Depends(require_permission("admin:read")),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(User).where(User.deleted_at.is_(None)).offset(skip).limit(limit)
    res = await db.execute(stmt)
    users = res.scalars().all()

    return [
        UserProfileResponse(
            id=u.id,
            email=u.email,
            username=u.username,
            display_name=u.display_name,
            avatar_url=u.avatar_url,
            email_verified=u.email_verified,
            is_active=u.is_active,
            is_admin=u.is_admin,
            mfa_enabled=u.mfa_enabled,
            created_at=u.created_at,
            last_login_at=u.last_login_at,
            roles=[r.name for r in u.roles] if u.roles else []
        ) for u in users
    ]


@router.post("/users/{user_id}/lock", status_code=status.HTTP_200_OK)
async def lock_user(
    user_id: uuid.UUID,
    admin_user: User = Depends(require_permission("admin:update")),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(User).where(User.id == user_id)
    res = await db.execute(stmt)
    target_user = res.scalar_one_or_none()

    if not target_user:
        raise InvalidTokenException("User not found")

    target_user.is_locked = True
    sec_log = SecurityLogService(db)
    await sec_log.log_audit("ACCOUNT_LOCKED_BY_ADMIN", user_id=admin_user.id, metadata={"target_user_id": str(user_id)})
    return {"message": f"User {target_user.email} has been locked."}


@router.post("/users/{user_id}/unlock", status_code=status.HTTP_200_OK)
async def unlock_user(
    user_id: uuid.UUID,
    admin_user: User = Depends(require_permission("admin:update")),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(User).where(User.id == user_id)
    res = await db.execute(stmt)
    target_user = res.scalar_one_or_none()

    if not target_user:
        raise InvalidTokenException("User not found")

    target_user.is_locked = False
    target_user.failed_login_attempts = 0
    target_user.locked_until = None

    sec_log = SecurityLogService(db)
    await sec_log.log_audit("ACCOUNT_UNLOCKED_BY_ADMIN", user_id=admin_user.id, metadata={"target_user_id": str(user_id)})
    return {"message": f"User {target_user.email} has been unlocked."}


@router.get("/audit-logs", response_model=List[AuditLogResponse])
async def list_audit_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    admin_user: User = Depends(require_permission("audit:read")),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(AuditLog).order_by(AuditLog.created_at.desc()).offset(skip).limit(limit)
    res = await db.execute(stmt)
    logs = res.scalars().all()
    return [
        AuditLogResponse(
            id=l.id,
            user_id=l.user_id,
            event_type=l.event_type,
            ip_address=l.ip_address,
            user_agent=l.user_agent,
            metadata_json=l.metadata_json,
            created_at=l.created_at
        ) for l in logs
    ]


@router.get("/security-events", response_model=List[SecurityEventResponse])
async def list_security_events(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    admin_user: User = Depends(require_permission("audit:read")),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(SecurityEvent).order_by(SecurityEvent.created_at.desc()).offset(skip).limit(limit)
    res = await db.execute(stmt)
    events = res.scalars().all()
    return [
        SecurityEventResponse(
            id=e.id,
            user_id=e.user_id,
            event_name=e.event_name,
            severity=e.severity,
            ip_address=e.ip_address,
            user_agent=e.user_agent,
            details=e.details,
            created_at=e.created_at
        ) for e in events
    ]
