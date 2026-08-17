from datetime import datetime, timezone
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database.connection import get_db
from infrastructure.database.models import User
from authentication.sessions.service import SessionService
from admin.security.service import SecurityLogService
from api.schemas.user import UserProfileResponse, UpdateProfileRequest
from api.dependencies.auth import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserProfileResponse)
async def get_me(user: User = Depends(get_current_user)):
    roles = [r.name for r in user.roles] if user.roles else []
    return UserProfileResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        display_name=user.display_name,
        avatar_url=user.avatar_url,
        email_verified=user.email_verified,
        is_active=user.is_active,
        is_admin=user.is_admin,
        mfa_enabled=user.mfa_enabled,
        created_at=user.created_at,
        last_login_at=user.last_login_at,
        roles=roles
    )


@router.patch("/me", response_model=UserProfileResponse)
async def update_me(
    payload: UpdateProfileRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if payload.display_name is not None:
        user.display_name = payload.display_name
    if payload.avatar_url is not None:
        user.avatar_url = payload.avatar_url
    if payload.phone is not None:
        user.phone = payload.phone

    roles = [r.name for r in user.roles] if user.roles else []
    return UserProfileResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        display_name=user.display_name,
        avatar_url=user.avatar_url,
        email_verified=user.email_verified,
        is_active=user.is_active,
        is_admin=user.is_admin,
        mfa_enabled=user.mfa_enabled,
        created_at=user.created_at,
        last_login_at=user.last_login_at,
        roles=roles
    )


@router.delete("/me", status_code=status.HTTP_200_OK)
async def delete_me(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    session_svc = SessionService(db)
    sec_log = SecurityLogService(db)

    # Soft Delete user
    user.deleted_at = datetime.now(timezone.utc)
    user.is_active = False

    # Revoke sessions
    await session_svc.revoke_all_user_sessions(user.id)
    await sec_log.log_audit("ACCOUNT_DELETED", user_id=user.id)

    return {"message": "Account has been deleted successfully."}
