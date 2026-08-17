import httpx
from typing import Dict, Any, Optional
from core.config.settings import settings
from core.exceptions.base import AioAuthException


class OAuthProvider:
    name: str

    async def get_authorization_url(self, state: str) -> str:
        raise NotImplementedError

    async def exchange_code(self, code: str) -> Dict[str, Any]:
        raise NotImplementedError

    async def get_user_profile(self, access_token: str) -> Dict[str, Any]:
        raise NotImplementedError


class GoogleOAuthProvider(OAuthProvider):
    name = "google"

    def __init__(self):
        self.client_id = settings.OAUTH_GOOGLE_CLIENT_ID
        self.client_secret = settings.OAUTH_GOOGLE_CLIENT_SECRET
        self.auth_url = "https://accounts.google.com/o/oauth2/v2/auth"
        self.token_url = "https://oauth2.googleapis.com/token"
        self.userinfo_url = "https://www.googleapis.com/oauth2/v3/userinfo"

    async def get_authorization_url(self, state: str) -> str:
        redirect_uri = f"{settings.APP_URL}/auth/oauth/google/callback"
        params = {
            "client_id": self.client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "access_type": "offline"
        }
        query = "&".join(f"{k}={v}" for k, v in params.items())
        return f"{self.auth_url}?{query}"

    async def exchange_code(self, code: str) -> Dict[str, Any]:
        redirect_uri = f"{settings.APP_URL}/auth/oauth/google/callback"
        data = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "code": code,
            "grant_type": "authorization_code",
            "redirect_uri": redirect_uri
        }
        async with httpx.AsyncClient() as client:
            resp = await client.post(self.token_url, data=data)
            if resp.status_code != 200:
                raise AioAuthException(code="OAUTH_EXCHANGE_FAILED", message="Failed to exchange OAuth code with Google")
            return resp.json()

    async def get_user_profile(self, access_token: str) -> Dict[str, Any]:
        headers = {"Authorization": f"Bearer {access_token}"}
        async with httpx.AsyncClient() as client:
            resp = await client.get(self.userinfo_url, headers=headers)
            if resp.status_code != 200:
                raise AioAuthException(code="OAUTH_USERINFO_FAILED", message="Failed to fetch Google user profile")
            data = resp.json()
            return {
                "provider_user_id": data.get("sub"),
                "email": data.get("email"),
                "email_verified": data.get("email_verified", False),
                "name": data.get("name"),
                "avatar_url": data.get("picture")
            }


class GitHubOAuthProvider(OAuthProvider):
    name = "github"

    def __init__(self):
        self.client_id = settings.OAUTH_GITHUB_CLIENT_ID
        self.client_secret = settings.OAUTH_GITHUB_CLIENT_SECRET
        self.auth_url = "https://github.com/login/oauth/authorize"
        self.token_url = "https://github.com/login/oauth/access_token"
        self.userinfo_url = "https://api.github.com/user"

    async def get_authorization_url(self, state: str) -> str:
        redirect_uri = f"{settings.APP_URL}/auth/oauth/github/callback"
        params = {
            "client_id": self.client_id,
            "redirect_uri": redirect_uri,
            "scope": "read:user user:email",
            "state": state
        }
        query = "&".join(f"{k}={v}" for k, v in params.items())
        return f"{self.auth_url}?{query}"

    async def exchange_code(self, code: str) -> Dict[str, Any]:
        headers = {"Accept": "application/json"}
        data = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "code": code
        }
        async with httpx.AsyncClient() as client:
            resp = await client.post(self.token_url, data=data, headers=headers)
            if resp.status_code != 200:
                raise AioAuthException(code="OAUTH_EXCHANGE_FAILED", message="Failed to exchange OAuth code with GitHub")
            return resp.json()

    async def get_user_profile(self, access_token: str) -> Dict[str, Any]:
        headers = {"Authorization": f"Bearer {access_token}", "Accept": "application/json"}
        async with httpx.AsyncClient() as client:
            resp = await client.get(self.userinfo_url, headers=headers)
            if resp.status_code != 200:
                raise AioAuthException(code="OAUTH_USERINFO_FAILED", message="Failed to fetch GitHub user profile")
            data = resp.json()
            return {
                "provider_user_id": str(data.get("id")),
                "email": data.get("email"),
                "email_verified": True if data.get("email") else False,
                "name": data.get("name") or data.get("login"),
                "avatar_url": data.get("avatar_url")
            }
