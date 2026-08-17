from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from core.config.settings import settings
from core.exceptions.base import AioAuthException
from core.logging.logger import logger
from infrastructure.redis.client import redis_service
from infrastructure.database.connection import init_db
from api.middleware.security import SecurityHeadersMiddleware
from api.middleware.rate_limiter import RateLimiterMiddleware

from api.routes.auth import router as auth_router
from api.routes.users import router as users_router
from api.routes.mfa import router as mfa_router
from api.routes.oauth import router as oauth_router
from api.routes.api_keys import router as api_keys_router
from api.routes.admin import router as admin_router
from api.routes.checkout import router as checkout_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup initialization
    logger.info("Initializing AioAuth Engine...")
    await redis_service.init_redis()
    await init_db()
    logger.info("AioAuth Engine startup complete.")
    yield
    # Shutdown cleanup
    await redis_service.close()
    logger.info("AioAuth Engine shutdown complete.")


app = FastAPI(
    title=settings.APP_NAME,
    description="Production-grade, highly secure, modular authentication and identity management system.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# 1. Security Headers Middleware
app.add_middleware(SecurityHeadersMiddleware)

# 2. Rate Limiting Middleware
app.add_middleware(RateLimiterMiddleware, max_requests=60, window_seconds=60)

# 3. CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"]
)


# Global Exception Handler for Uniform API Error Payload
@app.exception_handler(AioAuthException)
async def handle_aioauth_exception(request: Request, exc: AioAuthException):
    req_id = getattr(request.state, "request_id", "unknown")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "request_id": req_id,
                **exc.metadata
            }
        }
    )


@app.exception_handler(Exception)
async def handle_generic_exception(request: Request, exc: Exception):
    req_id = getattr(request.state, "request_id", "unknown")
    logger.error(f"Unhandled Exception [req_id={req_id}]: {str(exc)}", exc_info=True)
    # Mask internal error details in production
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An internal server error occurred",
                "request_id": req_id
            }
        }
    )


@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "environment": settings.APP_ENV
    }

# Register Router Modules
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(mfa_router)
app.include_router(oauth_router)
app.include_router(api_keys_router)
app.include_router(admin_router)
app.include_router(checkout_router)
