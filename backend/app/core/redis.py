"""
Redis Client and Cache Utilities.

Provides:
- Redis connection management
- Caching decorators
- Session storage
- Rate limiting support
"""

import json
import hashlib
from typing import Any, Optional, Callable, TypeVar
from functools import wraps
from datetime import timedelta

try:
    import redis.asyncio as redis
    REDIS_AVAILABLE = True
except ImportError:
    redis = None  # type: ignore
    REDIS_AVAILABLE = False

from app.config import settings


# Type variable for generic cache decorator
T = TypeVar('T')


class RedisClient:
    """
    Async Redis client wrapper.
    
    Falls back to in-memory cache if Redis is not available.
    """
    
    def __init__(self):
        self._client: Optional[redis.Redis] = None
        self._memory_cache: dict = {}  # Fallback
        self._connected = False
    
    async def connect(self) -> bool:
        """Connect to Redis."""
        if not REDIS_AVAILABLE:
            print("⚠️  Redis not installed, using in-memory cache")
            return False
        
        redis_url = getattr(settings, 'REDIS_URL', 'redis://localhost:6379/0')
        
        try:
            self._client = redis.from_url(
                redis_url,
                encoding="utf-8",
                decode_responses=True,
            )
            # Test connection
            await self._client.ping()
            self._connected = True
            print(f"✅ Connected to Redis at {redis_url}")
            return True
        except Exception as e:
            print(f"⚠️  Redis connection failed: {e}, using in-memory cache")
            self._client = None
            self._connected = False
            return False
    
    async def disconnect(self):
        """Disconnect from Redis."""
        if self._client:
            await self._client.close()
            self._connected = False
    
    @property
    def is_connected(self) -> bool:
        return self._connected and self._client is not None
    
    async def get(self, key: str) -> Optional[str]:
        """Get value by key."""
        if self.is_connected:
            return await self._client.get(key)
        return self._memory_cache.get(key)
    
    async def set(
        self,
        key: str,
        value: str,
        ex: Optional[int] = None,
    ) -> bool:
        """Set key-value with optional expiration (seconds)."""
        if self.is_connected:
            await self._client.set(key, value, ex=ex)
            return True
        self._memory_cache[key] = value
        return True
    
    async def delete(self, key: str) -> bool:
        """Delete a key."""
        if self.is_connected:
            await self._client.delete(key)
            return True
        self._memory_cache.pop(key, None)
        return True
    
    async def incr(self, key: str) -> int:
        """Increment a counter."""
        if self.is_connected:
            return await self._client.incr(key)
        current = int(self._memory_cache.get(key, 0))
        self._memory_cache[key] = str(current + 1)
        return current + 1
    
    async def expire(self, key: str, seconds: int) -> bool:
        """Set expiration on a key."""
        if self.is_connected:
            await self._client.expire(key, seconds)
            return True
        return True  # No-op for memory cache
    
    async def get_json(self, key: str) -> Optional[Any]:
        """Get and deserialize JSON."""
        value = await self.get(key)
        if value:
            return json.loads(value)
        return None
    
    async def set_json(
        self,
        key: str,
        value: Any,
        ex: Optional[int] = None,
    ) -> bool:
        """Serialize and set JSON."""
        return await self.set(key, json.dumps(value), ex=ex)


# Global Redis client
_redis_client: Optional[RedisClient] = None


async def get_redis() -> RedisClient:
    """Get the global Redis client."""
    global _redis_client
    if _redis_client is None:
        _redis_client = RedisClient()
        await _redis_client.connect()
    return _redis_client


def cache_key(*args, **kwargs) -> str:
    """Generate a cache key from arguments."""
    key_data = json.dumps({"args": args, "kwargs": kwargs}, sort_keys=True)
    return hashlib.md5(key_data.encode()).hexdigest()


def cached(
    prefix: str,
    ttl_seconds: int = 300,
):
    """
    Caching decorator for async functions.
    
    Usage:
        @cached("user", ttl_seconds=60)
        async def get_user(user_id: str):
            ...
    """
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> T:
            redis_client = await get_redis()
            
            # Generate cache key
            key = f"{prefix}:{cache_key(*args, **kwargs)}"
            
            # Try cache
            cached_value = await redis_client.get_json(key)
            if cached_value is not None:
                return cached_value
            
            # Execute function
            result = await func(*args, **kwargs)
            
            # Cache result
            await redis_client.set_json(key, result, ex=ttl_seconds)
            
            return result
        return wrapper
    return decorator


async def invalidate_cache(prefix: str, *args, **kwargs) -> bool:
    """Invalidate a cached value."""
    redis_client = await get_redis()
    key = f"{prefix}:{cache_key(*args, **kwargs)}"
    return await redis_client.delete(key)
