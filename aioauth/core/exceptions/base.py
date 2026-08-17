from typing import Any, Dict, Optional
from fastapi import status


class AioAuthException(Exception):
    """Base exception for all AioAuth domain errors."""
    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        metadata: Optional[Dict[str, Any]] = None
    ):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.metadata = metadata or {}
        super().__init__(self.message)


class InvalidCredentialsException(AioAuthException):
    def __init__(self, message: str = "Invalid email/username or password"):
        super().__init__(
            code="INVALID_CREDENTIALS",
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED
        )


class AccountLockedException(AioAuthException):
    def __init__(self, message: str = "Account is temporarily locked due to failed login attempts"):
        super().__init__(
            code="ACCOUNT_LOCKED",
            message=message,
            status_code=status.HTTP_423_LOCKED
        )


class AccountInactiveException(AioAuthException):
    def __init__(self, message: str = "Account is disabled or inactive"):
        super().__init__(
            code="ACCOUNT_INACTIVE",
            message=message,
            status_code=status.HTTP_403_FORBIDDEN
        )


class UserAlreadyExistsException(AioAuthException):
    def __init__(self, message: str = "User with given email or username already exists"):
        super().__init__(
            code="USER_ALREADY_EXISTS",
            message=message,
            status_code=status.HTTP_409_CONFLICT
        )


class InvalidTokenException(AioAuthException):
    def __init__(self, message: str = "Token is invalid, expired, or revoked"):
        super().__init__(
            code="INVALID_TOKEN",
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED
        )


class TokenReuseDetectedException(AioAuthException):
    def __init__(self, message: str = "Security alert: Revoked refresh token reuse detected"):
        super().__init__(
            code="TOKEN_REUSE_DETECTED",
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED
        )


class PermissionDeniedException(AioAuthException):
    def __init__(self, message: str = "Permission denied"):
        super().__init__(
            code="PERMISSION_DENIED",
            message=message,
            status_code=status.HTTP_403_FORBIDDEN
        )


class RateLimitExceededException(AioAuthException):
    def __init__(self, message: str = "Rate limit exceeded. Please try again later."):
        super().__init__(
            code="RATE_LIMIT_EXCEEDED",
            message=message,
            status_code=status.HTTP_429_TOO_MANY_REQUESTS
        )


class MfaRequiredException(AioAuthException):
    def __init__(self, mfa_token: str, message: str = "Multi-factor authentication required"):
        super().__init__(
            code="MFA_REQUIRED",
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            metadata={"mfa_token": mfa_token}
        )


class MfaInvalidCodeException(AioAuthException):
    def __init__(self, message: str = "Invalid multi-factor authentication code"):
        super().__init__(
            code="INVALID_MFA_CODE",
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED
        )
