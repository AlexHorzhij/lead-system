import redis.asyncio as redis
from .config import settings


class RedisManager:
    def __init__(self):
        self.redis_url = settings.REDIS_URL
        self.client = None

    async def connect(self):
        if self.client is None:
            self.client = redis.from_url(self.redis_url, decode_responses=True)
        return self.client

    async def disconnect(self):
        if self.client:
            await self.client.close()
            self.client = None


redis_manager = RedisManager()


async def get_redis():
    client = await redis_manager.connect()
    try:
        yield client
    finally:
        pass
