from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database.connection import get_db
from infrastructure.database.models import User
from authentication.mfa.service import MfaService
from authentication.sessions.service import SessionService
from admin.security.service import SecurityLogService
from core.exceptions.base import MfaInvalidCodeException, AioAuthException
from api.schemas.auth import (
    MfaSetupResponse, MfaVerifyRequest, MfaRecoveryRequest, MfaConfirmResponse, TokenResponse
)
from api.dependencies.auth import get_current_user

router = APIRouter(prefix="/auth/mfa", tags=["MFA / 2FA"])


@router.post("/setup", response_model=MfaSetupResponse)
async def setup_mfa(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    mfa_svc = MfaService(db)
    raw_secret, uri, qr_b64 = await mfa_svc.setup_mfa(user)
    return MfaSetupResponse(
        secret=raw_secret,
        provisioning_uri=uri,
        qr_code_base64=qr_b64
    )


@router.post("/verify", response_model=MfaConfirmResponse)
async def confirm_mfa_setup(
    payload: MfaVerifyRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    mfa_svc = MfaService(db)
    sec_log = SecurityLogService(db)
    recovery_codes = await mfa_svc.confirm_mfa_setup(user, payload.code)
    await sec_log.log_audit("MFA_ENABLED", user_id=user.id)
    return MfaConfirmResponse(
        message="MFA enabled successfully. Save your recovery codes in a secure location.",
        recovery_codes=recovery_codes
    )


@router.post("/disable", status_code=status.HTTP_200_OK)
async def disable_mfa(
    payload: MfaVerifyRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    mfa_svc = MfaService(db)
    sec_log = SecurityLogService(db)

    # Verify TOTP code first
    valid = await mfa_svc.verify_totp(user.id, payload.code)
    if not valid:
        raise MfaInvalidCodeException("Invalid TOTP code")

    await mfa_svc.disable_mfa(user)
    await sec_log.log_audit("MFA_DISABLED", user_id=user.id)
    return {"message": "MFA has been disabled"}


@router.post("/recovery", response_model=TokenResponse)
async def authenticate_recovery_code(
    payload: MfaRecoveryRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    mfa_svc = MfaService(db)
    session_svc = SessionService(db)
    sec_log = SecurityLogService(db)

    valid = await mfa_svc.verify_recovery_code(user.id, payload.recovery_code)
    if not valid:
        await sec_log.log_security_event("MFA_RECOVERY_FAILED", severity="WARNING", user_id=user.id)
        raise MfaInvalidCodeException("Invalid or already used recovery code")

    session, access_token, refresh_token = await session_svc.create_session(user_id=user.id)
    await sec_log.log_audit("MFA_RECOVERY_SUCCESS", user_id=user.id)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token
    )
