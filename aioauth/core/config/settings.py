import json
from typing import List, Union
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True
    )

    APP_ENV: str = Field(default="development")
    APP_NAME: str = Field(default="AioAuth")
    APP_URL: str = Field(default="http://localhost:8000")

    # Cryptography & Security
    SECRET_KEY: str = Field(default="aioauth_super_secret_development_key_change_in_production_32bytes")
    ENCRYPTION_KEY: str = Field(default="dGhpc2lzYWZha2VrZXlmb3JkZXZlbG9wbWVudDEyMw==")

    # Database & Redis
    DATABASE_URL: str = Field(default="postgresql+asyncpg://postgres:postgres@localhost:5432/aioauth")
    REDIS_URL: str = Field(default="redis://localhost:6379/0")

    # JWT Settings
    JWT_ALGORITHM: str = Field(default="HS256")
    JWT_SECRET_KEY: str = Field(default="aioauth_jwt_secret_key_change_in_production_32bytes")
    JWT_ISSUER: str = Field(default="aioauth")
    JWT_AUDIENCE: str = Field(default="aioauth-api")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=15)
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7)

    # Password Policy
    PASSWORD_MIN_LENGTH: int = Field(default=10)
    ARGON2_TIME_COST: int = Field(default=3)
    ARGON2_MEMORY_COST: int = Field(default=65536)
    ARGON2_PARALLELISM: int = Field(default=4)

    # Lockout & Rate Limiting
    MAX_LOGIN_ATTEMPTS: int = Field(default=5)
    ACCOUNT_LOCKOUT_MINUTES: int = Field(default=15)

    # SMTP Configuration
    SMTP_HOST: str = Field(default="localhost")
    SMTP_PORT: int = Field(default=1025)
    SMTP_USER: str = Field(default="")
    SMTP_PASSWORD: str = Field(default="")
    EMAILS_FROM_EMAIL: str = Field(default="noreply@aioauth.dev")
    EMAILS_FROM_NAME: str = Field(default="AioAuth Security")

    # OAuth Providers
    OAUTH_GOOGLE_CLIENT_ID: str = Field(default="")
    OAUTH_GOOGLE_CLIENT_SECRET: str = Field(default="")
    OAUTH_GITHUB_CLIENT_ID: str = Field(default="")
    OAUTH_GITHUB_CLIENT_SECRET: str = Field(default="")

    # CORS Configuration
    ALLOWED_ORIGINS: Union[List[str], str] = Field(
        default=["http://localhost:3000", "http://localhost:5173", "https://aioauth.vercel.app"]
    )

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_allowed_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            if v.startswith("["):
                try:
                    return json.loads(v)
                except Exception:
                    pass
            return [i.strip() for i in v.split(",") if i.strip()]
        return v

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.lower() in ("production", "prod")


settings = Settings()
