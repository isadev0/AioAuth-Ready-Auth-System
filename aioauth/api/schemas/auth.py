import uuid
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, Field


# Registration Schemas
class RegisterRequest(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=10)
    display_name: Optional[str] = None


class RegisterResponse(BaseModel):
    user_id: uuid.UUID
    email: str
    username: str
    message: str = "Registration successful. Please check your email to verify your account."


# Login Schemas
class LoginRequest(BaseModel):
    identifier: str = Field(..., description="Email or Username")
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int = 900  # 15 minutes in seconds


class MfaRequiredResponse(BaseModel):
    mfa_required: bool = True
    mfa_token: str
    message: str = "Multi-factor authentication required"


# Refresh Token Schema
class RefreshTokenRequest(BaseModel):
    refresh_token: str


# Verification & Reset Schemas
class VerifyEmailRequest(BaseModel):
    token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=10)


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=10)


# Session Schemas
class SessionResponse(BaseModel):
    id: uuid.UUID
    ip_address: Optional[str]
    user_agent: Optional[str]
    device_name: Optional[str]
    last_seen_at: datetime
    created_at: datetime
    is_current: bool = False


# MFA Schemas
class MfaSetupResponse(BaseModel):
    secret: str
    provisioning_uri: str
    qr_code_base64: str


class MfaVerifyRequest(BaseModel):
    code: str


class MfaRecoveryRequest(BaseModel):
    recovery_code: str


class MfaConfirmResponse(BaseModel):
    message: str = "MFA enabled successfully"
    recovery_codes: List[str]


# API Key Schemas
class CreateApiKeyRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    expires_in_days: Optional[int] = None


class CreateApiKeyResponse(BaseModel):
    id: uuid.UUID
    name: str
    prefix: str
    api_key: str  # Displayed ONLY once
    message: str = "API Key created successfully. Store this secret securely as it will not be shown again."


class ApiKeyResponse(BaseModel):
    id: uuid.UUID
    name: str
    prefix: str
    created_at: datetime
    last_used_at: Optional[datetime]
    expires_at: Optional[datetime]
