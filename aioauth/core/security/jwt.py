from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional
import jwt
from pydantic import BaseModel

from core.config.settings import settings
from core.exceptions.base import InvalidTokenException


class TokenPayload(BaseModel):
    sub: str
    session_id: str
    token_type: str = "access"
    iss: str
    aud: str
    exp: datetime
    iat: datetime
    nbf: datetime
    jti: Optional[str] = None


class JWTService:
    def __init__(self):
        self.secret_key = settings.JWT_SECRET_KEY
        self.algorithm = settings.JWT_ALGORITHM
        self.issuer = settings.JWT_ISSUER
        self.audience = settings.JWT_AUDIENCE
        self.access_expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES

    def create_access_token(self, user_id: str, session_id: str, extra_claims: Optional[Dict[str, Any]] = None) -> str:
        """Create a short-lived signed JWT access token."""
        now = datetime.now(timezone.utc)
        expire = now + timedelta(minutes=self.access_expire_minutes)

        payload = {
            "sub": str(user_id),
            "session_id": str(session_id),
            "token_type": "access",
            "iss": self.issuer,
            "aud": self.audience,
            "iat": now,
            "nbf": now,
            "exp": expire,
        }

        if extra_claims:
            # Filter out sensitive fields
            forbidden = {"password_hash", "email", "secret", "mfa_secret"}
            safe_claims = {k: v for k, v in extra_claims.items() if k not in forbidden}
            payload.update(safe_claims)

        encoded = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return encoded

    def decode_access_token(self, token: str) -> Dict[str, Any]:
        """Decode and validate a JWT access token."""
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm],
                issuer=self.issuer,
                audience=self.audience,
                options={
                    "verify_signature": True,
                    "verify_exp": True,
                    "verify_nbf": True,
                    "verify_iat": True,
                    "verify_aud": True,
                    "verify_iss": True,
                    "require": ["sub", "session_id", "token_type", "exp", "iss", "aud"]
                }
            )

            if payload.get("token_type") != "access":
                raise InvalidTokenException("Invalid token type")

            return payload
        except jwt.ExpiredSignatureError:
            raise InvalidTokenException("Token has expired")
        except jwt.InvalidAlgorithmError:
            raise InvalidTokenException("Invalid token algorithm")
        except jwt.PyJWTError as e:
            raise InvalidTokenException(f"Token decoding failed: {str(e)}")


jwt_service = JWTService()
