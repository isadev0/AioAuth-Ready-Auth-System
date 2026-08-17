from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from infrastructure.redis.client import redis_service
from core.exceptions.base import RateLimitExceededException


class RateLimiterMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_requests: int = 60, window_seconds: int = 60):
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds

    async def dispatch(self, request: Request, call_next):
        # Rate limit authentication critical routes
        path = request.url.path
        if any(path.startswith(p) for p in ["/auth/login", "/auth/register", "/auth/forgot-password", "/auth/mfa"]):
            client_ip = request.client.host if request.client else "unknown"
            redis_key = f"rate_limit:{path}:{client_ip}"

            current_count = await redis_service.increment(redis_key, ttl=self.window_seconds)
            if current_count > self.max_requests:
                raise RateLimitExceededException(f"Too many requests to {path}. Limit is {self.max_requests} per minute.")

        return await call_next(request)
