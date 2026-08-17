import uuid
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr


class UserProfileResponse(BaseModel):
    id: uuid.UUID
    email: EmailStr
    username: str
    display_name: Optional[str]
    avatar_url: Optional[str]
    email_verified: bool
    is_active: bool
    is_admin: bool
    mfa_enabled: bool
    created_at: datetime
    last_login_at: Optional[datetime]
    roles: List[str] = []


class UpdateProfileRequest(BaseModel):
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None
    phone: Optional[str] = None
