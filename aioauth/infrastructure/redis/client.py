from typing import Optional
import redis.asyncio as aioredis
from core.config.settings import settings
from core.logging.logger import logger


class RedisService:
    def __init__(self):
        self.redis: Optional[aioredis.Redis] = None

    async def init_redis(self):
        try:
            self.redis = aioredis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True
            )
            await self.redis.ping()
            logger.info("Connected to Redis successfully")
        except Exception as e:
            logger.warning(f"Redis connection failed, running in degraded memory fallback mode: {e}")
            self.redis = None

    async def close(self):
        if self.redis:
            await self.redis.close()

    async def get(self, key: str) -> Optional[str]:
        if not self.redis:
            return None
        try:
            return await self.redis.get(key)
        except Exception:
            return None

    async def set(self, key: str, value: str, expire: int = 300) -> bool:
        if not self.redis:
            return False
        try:
            return await self.redis.set(key, value, ex=expire)
        except Exception:
            return False

    async def delete(self, key: str) -> bool:
        if not self.redis:
            return False
        try:
            await self.redis.delete(key)
            return True
        except Exception:
            return False

    async def increment(self, key: str, ttl: int = 60) -> int:
        if not self.redis:
            return 1
        try:
            pipe = self.redis.pipeline()
            pipe.incr(key)
            pipe.expire(key, ttl)
            res = await pipe.execute()
            return res[0]
        except Exception:
            return 1


redis_service = RedisService()
