from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from core.security.crypto import crypto_service
from core.exceptions.base import AioAuthException
from infrastructure.database.connection import get_db
from infrastructure.database.models import User, OAuthAccount
from infrastructure.redis.client import redis_service
from oauth.providers.service import GoogleOAuthProvider, GitHubOAuthProvider
from authentication.sessions.service import SessionService
from admin.security.service import SecurityLogService
from api.schemas.auth import TokenResponse

router = APIRouter(prefix="/auth/oauth", tags=["OAuth2 / Social Login"])

PROVIDERS = {
    "google": GoogleOAuthProvider(),
    "github": GitHubOAuthProvider()
}


@router.get("/{provider}")
async def initiate_oauth(provider: str):
    if provider not in PROVIDERS:
        raise AioAuthException(code="OAUTH_PROVIDER_UNSUPPORTED", message=f"Provider '{provider}' is not supported")

    prov = PROVIDERS[provider]
    state = crypto_service.generate_token(32)
    # Save CSRF state challenge in Redis (expires in 10 mins)
    await redis_service.set(f"oauth_state:{state}", provider, expire=600)

    auth_url = await prov.get_authorization_url(state)
    return RedirectResponse(url=auth_url)


@router.get("/{provider}/callback", response_model=TokenResponse)
async def oauth_callback(
    provider: str,
    code: str,
    state: str,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    # Verify state CSRF challenge
    stored_provider = await redis_service.get(f"oauth_state:{state}")
    if not stored_provider or stored_provider != provider:
        raise AioAuthException(code="OAUTH_STATE_INVALID", message="Invalid or expired OAuth state token")

    await redis_service.delete(f"oauth_state:{state}")

    prov = PROVIDERS.get(provider)
    if not prov:
        raise AioAuthException(code="OAUTH_PROVIDER_UNSUPPORTED", message=f"Provider '{provider}' not supported")

    tokens = await prov.exchange_code(code)
    access_token_prov = tokens.get("access_token")
    if not access_token_prov:
        raise AioAuthException(code="OAUTH_EXCHANGE_FAILED", message="Failed to obtain access token from OAuth provider")

    profile = await prov.get_user_profile(access_token_prov)
    prov_user_id = profile.get("provider_user_id")
    email = profile.get("email")

    if not prov_user_id:
        raise AioAuthException(code="OAUTH_PROFILE_INVALID", message="OAuth provider user profile is missing ID")

    # Find existing OAuth link
    stmt_oauth = select(OAuthAccount).where(OAuthAccount.provider == provider, OAuthAccount.provider_user_id == prov_user_id)
    res_oauth = await db.execute(stmt_oauth)
    oauth_acc = res_oauth.scalar_one_or_none()

    user = None
    if oauth_acc:
        stmt_u = select(User).where(User.id == oauth_acc.user_id)
        res_u = await db.execute(stmt_u)
        user = res_u.scalar_one_or_none()

    if not user and email:
        # Auto-link if user with same verified email exists
        stmt_e = select(User).where(User.email == email)
        res_e = await db.execute(stmt_e)
        user = res_e.scalar_one_or_none()

    if not user:
        # Create new user via OAuth
        username = f"{provider}_{prov_user_id[:8]}"
        dummy_pass = crypto_service.generate_token(32)
        user = User(
            email=email or f"{prov_user_id}@{provider}.oauth",
            username=username,
            password_hash=dummy_pass,
            display_name=profile.get("name"),
            avatar_url=profile.get("avatar_url"),
            email_verified=profile.get("email_verified", True),
            is_active=True
        )
        db.add(user)
        await db.flush()

    # Link OAuth account if not linked
    if not oauth_acc:
        new_link = OAuthAccount(
            user_id=user.id,
            provider=provider,
            provider_user_id=prov_user_id,
            provider_email=email
        )
        db.add(new_link)
        await db.flush()

    # Create Session & Issue AioAuth Tokens
    ip = request.client.host if request.client else None
    ua = request.headers.get("User-Agent")

    session_svc = SessionService(db)
    sec_log = SecurityLogService(db)

    session, access_token, refresh_token = await session_svc.create_session(user_id=user.id, ip_address=ip, user_agent=ua)
    await sec_log.log_audit("OAUTH_LOGIN", user_id=user.id, metadata={"provider": provider})

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token
    )
