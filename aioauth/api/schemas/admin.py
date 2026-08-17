import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class AuditLogResponse(BaseModel):
    id: uuid.UUID
    user_id: Optional[uuid.UUID]
    event_type: str
    ip_address: Optional[str]
    user_agent: Optional[str]
    metadata_json: Optional[Dict[str, Any]]
    created_at: datetime


class SecurityEventResponse(BaseModel):
    id: uuid.UUID
    user_id: Optional[uuid.UUID]
    event_name: str
    severity: str
    ip_address: Optional[str]
    user_agent: Optional[str]
    details: Optional[Dict[str, Any]]
    created_at: datetime


class AdminUpdateUserRequest(BaseModel):
    is_active: Optional[bool] = None
    is_admin: Optional[bool] = None
    is_locked: Optional[bool] = None
    roles: Optional[List[str]] = None
