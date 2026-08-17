import uuid
from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database.connection import get_db
from infrastructure.database.models import User
from identity.credentials.api_key_service import ApiKeyService
from admin.security.service import SecurityLogService
from core.exceptions.base import InvalidTokenException
from api.schemas.auth import CreateApiKeyRequest, CreateApiKeyResponse, ApiKeyResponse
from api.dependencies.auth import get_current_user

router = APIRouter(prefix="/api-keys", tags=["API Keys"])


@router.post("", response_model=CreateApiKeyResponse, status_code=status.HTTP_201_CREATED)
async def create_api_key(
    payload: CreateApiKeyRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = ApiKeyService(db)
    sec_log = SecurityLogService(db)

    raw_key, api_key_model = await service.create_api_key(
        user_id=user.id,
        name=payload.name,
        expires_in_days=payload.expires_in_days
    )

    await sec_log.log_audit("API_KEY_CREATED", user_id=user.id, metadata={"name": payload.name})

    return CreateApiKeyResponse(
        id=api_key_model.id,
        name=api_key_model.name,
        prefix=api_key_model.prefix,
        api_key=raw_key
    )


@router.get("", response_model=List[ApiKeyResponse])
async def list_api_keys(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = ApiKeyService(db)
    keys = await service.list_user_keys(user.id)
    return [
        ApiKeyResponse(
            id=k.id,
            name=k.name,
            prefix=k.prefix,
            created_at=k.created_at,
            last_used_at=k.last_used_at,
            expires_at=k.expires_at
        ) for k in keys
    ]


@router.delete("/{api_key_id}", status_code=status.HTTP_200_OK)
async def revoke_api_key(
    api_key_id: uuid.UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = ApiKeyService(db)
    sec_log = SecurityLogService(db)

    success = await service.revoke_api_key(api_key_id, user.id)
    if not success:
        raise InvalidTokenException("API Key not found or already revoked")

    await sec_log.log_audit("API_KEY_REVOKED", user_id=user.id, metadata={"key_id": str(api_key_id)})
    return {"message": "API Key revoked successfully"}
