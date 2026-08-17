import uuid
from typing import Any, Dict, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from infrastructure.database.models import AuditLog, SecurityEvent
from core.logging.logger import logger


class SecurityLogService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def log_audit(
        self,
        event_type: str,
        user_id: Optional[uuid.UUID] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Record an audit log entry."""
        audit = AuditLog(
            user_id=user_id,
            event_type=event_type,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata_json=metadata or {}
        )
        self.db.add(audit)
        await self.db.flush()
        logger.info(f"AUDIT_LOG [{event_type}] user={user_id} ip={ip_address}")

    async def log_security_event(
        self,
        event_name: str,
        severity: str = "INFO",
        user_id: Optional[uuid.UUID] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        """Record a critical security event."""
        sec_event = SecurityEvent(
            user_id=user_id,
            event_name=event_name,
            severity=severity.upper(),
            ip_address=ip_address,
            user_agent=user_agent,
            details=details or {}
        )
        self.db.add(sec_event)
        await self.db.flush()
        logger.warning(f"SECURITY_EVENT [{event_name}] [{severity}] user={user_id} ip={ip_address}")
