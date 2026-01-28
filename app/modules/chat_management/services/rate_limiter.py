import redis.asyncio as redis

class RateLimiter:
    def __init__(self, redis_url: str):
        self.redis = redis.from_url(redis_url, decode_responses=True)

    async def check_limit(self, key: str, limit: int, window_seconds: int):
        count = await self.redis.get(key)
        if count is None:
            # Set key with expiration
            await self.redis.set(key, 1, ex=window_seconds)
            return True
        elif int(count) < limit:
            # Increment the counter
            await self.redis.incr(key)
            return True
        return False