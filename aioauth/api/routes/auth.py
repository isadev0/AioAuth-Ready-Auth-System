import uuid
from datetime import datetime, timezone, timedelta
from typing import List
from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from core.config.settings import settings
from core.security.crypto import password_service, crypto_service
from core.exceptions.base import (
    InvalidCredentialsException, UserAlreadyExistsException, AccountLockedException,
    AccountInactiveException, InvalidTokenException, MfaRequiredException
)
from infrastructure.database.connection import get_db
from infrastructure.database.models import User, EmailVerificationToken, PasswordResetToken
from identity.users.repository import UserRepository
from authentication.sessions.service import SessionService
from authentication.mfa.service import MfaService
from admin.security.service import SecurityLogService
from infrastructure.email.smtp_client import email_service
from api.schemas.auth import (
    RegisterRequest, RegisterResponse, LoginRequest, TokenResponse, MfaRequiredResponse,
    RefreshTokenRequest, VerifyEmailRequest, ForgotPasswordRequest, ResetPasswordRequest,
    ChangePasswordRequest, SessionResponse
)
from api.dependencies.auth import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    repo = UserRepository(db)
    sec_log = SecurityLogService(db)

    # Email/Username uniqueness check
    if await repo.get_by_email(payload.email):
        raise UserAlreadyExistsException("A user with this email already exists")
    if await repo.get_by_username(payload.username):
        raise UserAlreadyExistsException("A user with this username already exists")

    # Hash password with Argon2id
    hashed_pwd = password_service.hash_password(payload.password)

    user = User(
        email=payload.email.strip().lower(),
        username=payload.username.strip().lower(),
        password_hash=hashed_pwd,
        display_name=payload.display_name,
        email_verified=False,
        is_active=True
    )
    await repo.create_user(user)

    # Generate Email Verification Token
    raw_token = crypto_service.generate_token(32)
    token_hash = crypto_service.hash_token(raw_token)
    verif_entry = EmailVerificationToken(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=24)
    )
    db.add(verif_entry)

    # Send verification email
    await email_service.send_verification_email(user.email, raw_token)

    # Security Log
    ip = request.client.host if request.client else None
    ua = request.headers.get("User-Agent")
    await sec_log.log_audit("USER_REGISTERED", user_id=user.id, ip_address=ip, user_agent=ua)

    return RegisterResponse(
        user_id=user.id,
        email=user.email,
        username=user.username
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    repo = UserRepository(db)
    sec_log = SecurityLogService(db)
    session_svc = SessionService(db)
    mfa_svc = MfaService(db)

    ip = request.client.host if request.client else None
    ua = request.headers.get("User-Agent")

    user = await repo.get_by_identifier(payload.identifier)
    
    # Secure Failure Response (Avoid enumeration)
    if not user:
        await sec_log.log_security_event("LOGIN_FAILED_UNKNOWN_USER", severity="WARNING", ip_address=ip, user_agent=ua)
        raise InvalidCredentialsException()

    # Lockout check
    if user.is_locked:
        if user.locked_until and user.locked_until > datetime.now(timezone.utc):
            raise AccountLockedException()
        else:
            user.is_locked = False
            user.failed_login_attempts = 0

    if not user.is_active:
        raise AccountInactiveException()

    # Password Verification
    if not password_service.verify_password(user.password_hash, payload.password):
        await repo.update_failed_login(user, settings.MAX_LOGIN_ATTEMPTS, settings.ACCOUNT_LOCKOUT_MINUTES)
        await sec_log.log_security_event("LOGIN_FAILED_INVALID_PASSWORD", severity="WARNING", user_id=user.id, ip_address=ip, user_agent=ua)
        raise InvalidCredentialsException()

    # MFA Challenge Check
    if user.mfa_enabled:
        # Issue temporary MFA challenge token
        mfa_token = crypto_service.generate_token(32)
        raise MfaRequiredException(mfa_token=mfa_token)

    # Success: Reset failed attempts & create session
    await repo.reset_failed_login(user, ip_address=ip)
    session, access_token, refresh_token = await session_svc.create_session(
        user_id=user.id,
        ip_address=ip,
        user_agent=ua
    )

    await sec_log.log_audit("LOGIN_SUCCESS", user_id=user.id, ip_address=ip, user_agent=ua)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_tokens(
    payload: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    session_svc = SessionService(db)
    access_token, new_refresh_token = await session_svc.rotate_refresh_token(payload.refresh_token)

    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    user: User = Depends(get_current_user),
    request: Request = None,
    db: AsyncSession = Depends(get_db)
):
    # Extract session_id from state if populated, else revoke active session
    sec_log = SecurityLogService(db)
    session_svc = SessionService(db)
    await session_svc.revoke_all_user_sessions(user.id)
    await sec_log.log_audit("LOGOUT", user_id=user.id)
    return {"message": "Logged out successfully"}


@router.post("/logout-all", status_code=status.HTTP_200_OK)
async def logout_all(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    session_svc = SessionService(db)
    sec_log = SecurityLogService(db)
    await session_svc.revoke_all_user_sessions(user.id)
    await sec_log.log_audit("LOGOUT_ALL", user_id=user.id)
    return {"message": "All sessions terminated successfully"}


@router.post("/verify-email", status_code=status.HTTP_200_OK)
async def verify_email(payload: VerifyEmailRequest, db: AsyncSession = Depends(get_db)):
    token_hash = crypto_service.hash_token(payload.token)
    stmt = select(EmailVerificationToken).where(
        EmailVerificationToken.token_hash == token_hash,
        EmailVerificationToken.is_used.is_(False)
    )
    res = await db.execute(stmt)
    entry = res.scalar_one_or_none()

    if not entry or entry.expires_at < datetime.now(timezone.utc):
        raise InvalidTokenException("Invalid or expired email verification token")

    entry.is_used = True
    stmt_u = select(User).where(User.id == entry.user_id)
    res_u = await db.execute(stmt_u)
    user = res_u.scalar_one_or_none()
    if user:
        user.email_verified = True

    return {"message": "Email verified successfully"}


@router.post("/forgot-password", status_code=status.HTTP_200_OK)
async def forgot_password(payload: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    repo = UserRepository(db)
    user = await repo.get_by_email(payload.email)

    # Avoid account enumeration: always return success message regardless
    if user and user.is_active:
        raw_token = crypto_service.generate_token(32)
        token_hash = crypto_service.hash_token(raw_token)
        reset_entry = PasswordResetToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=1)
        )
        db.add(reset_entry)
        await email_service.send_password_reset_email(user.email, raw_token)

    return {"message": "If an account exists with this email, a password reset link has been sent."}


@router.post("/reset-password", status_code=status.HTTP_200_OK)
async def reset_password(payload: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    token_hash = crypto_service.hash_token(payload.token)
    stmt = select(PasswordResetToken).where(
        PasswordResetToken.token_hash == token_hash,
        PasswordResetToken.is_used.is_(False)
    )
    res = await db.execute(stmt)
    entry = res.scalar_one_or_none()

    if not entry or entry.expires_at < datetime.now(timezone.utc):
        raise InvalidTokenException("Invalid or expired password reset token")

    entry.is_used = True
    stmt_u = select(User).where(User.id == entry.user_id)
    res_u = await db.execute(stmt_u)
    user = res_u.scalar_one_or_none()

    if user:
        user.password_hash = password_service.hash_password(payload.new_password)
        session_svc = SessionService(db)
        await session_svc.revoke_all_user_sessions(user.id)

    return {"message": "Password reset successfully. Please log in with your new password."}


@router.get("/sessions", response_model=List[SessionResponse])
async def get_active_sessions(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    session_svc = SessionService(db)
    sessions = await session_svc.get_active_user_sessions(user.id)
    return [
        SessionResponse(
            id=s.id,
            ip_address=s.ip_address,
            user_agent=s.user_agent,
            device_name=s.device_name,
            last_seen_at=s.last_seen_at,
            created_at=s.created_at
        ) for s in sessions
    ]


@router.delete("/sessions/{session_id}", status_code=status.HTTP_200_OK)
async def revoke_session(session_id: uuid.UUID, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    session_svc = SessionService(db)
    success = await session_svc.revoke_session(session_id, user.id)
    if not success:
        raise InvalidTokenException("Session not found or already revoked")
    return {"message": "Session revoked successfully"}
