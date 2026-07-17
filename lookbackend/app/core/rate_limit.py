from fastapi import HTTPException, status
from redis.asyncio import Redis


async def enforce_rate_limit(redis: Redis, key: str, limit: int, window_seconds: int) -> None:
    """Fixed-window limiter backed by Redis (shared across workers/instances).

    Raises 429 once `key` has been hit more than `limit` times within `window_seconds`.
    """
    current = await redis.incr(key)
    if current == 1:
        await redis.expire(key, window_seconds)
    if current > limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests, please try again later.",
        )
