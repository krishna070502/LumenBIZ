"""
Rate Limiting Middleware.

Provides:
- Request rate limiting per IP/user
- Sliding window algorithm
- Configurable limits per endpoint
- Abuse protection
"""

from typing import Optional, Dict, Callable
from datetime import datetime
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from app.core.redis import get_redis


class RateLimitConfig:
    """Rate limit configuration per endpoint pattern."""
    
    # Default limits (requests per minute)
    DEFAULT_LIMITS = {
        "/api/v1/auth/login": 10,
        "/api/v1/auth/register": 5,
        "/api/v1/orchestrate": 20,
        "/api/v1/orchestrate/stream": 20,
        "/api/v1/documents/generate": 30,
        "/api/v1/analytics": 60,
        "default": 100,
    }
    
    # Burst limits (max requests in 10 seconds)
    BURST_LIMITS = {
        "/api/v1/auth/login": 5,
        "/api/v1/auth/register": 2,
        "default": 20,
    }
    
    @classmethod
    def get_limit(cls, path: str) -> int:
        """Get rate limit for a path."""
        for pattern, limit in cls.DEFAULT_LIMITS.items():
            if path.startswith(pattern):
                return limit
        return cls.DEFAULT_LIMITS["default"]
    
    @classmethod
    def get_burst_limit(cls, path: str) -> int:
        """Get burst limit for a path."""
        for pattern, limit in cls.BURST_LIMITS.items():
            if path.startswith(pattern):
                return limit
        return cls.BURST_LIMITS["default"]


class RateLimiter:
    """
    Sliding window rate limiter.
    
    Uses Redis for distributed rate limiting,
    falls back to in-memory for single-instance mode.
    """
    
    def __init__(self):
        self._memory_store: Dict[str, list] = {}
    
    async def is_allowed(
        self,
        key: str,
        limit: int,
        window_seconds: int = 60,
    ) -> tuple[bool, int, int]:
        """
        Check if request is allowed.
        
        Returns: (allowed, remaining, reset_time)
        """
        redis = await get_redis()
        now = datetime.utcnow().timestamp()
        window_start = now - window_seconds
        
        if redis.is_connected:
            # Redis-based sliding window
            pipe_key = f"ratelimit:{key}"
            
            # Remove old entries and count
            await redis._client.zremrangebyscore(pipe_key, 0, window_start)
            count = await redis._client.zcard(pipe_key)
            
            if count >= limit:
                ttl = await redis._client.ttl(pipe_key)
                return False, 0, int(ttl) if ttl > 0 else window_seconds
            
            # Add current request
            await redis._client.zadd(pipe_key, {str(now): now})
            await redis._client.expire(pipe_key, window_seconds)
            
            remaining = limit - count - 1
            return True, remaining, window_seconds
        
        # In-memory fallback
        if key not in self._memory_store:
            self._memory_store[key] = []
        
        # Clean old entries
        self._memory_store[key] = [
            ts for ts in self._memory_store[key] if ts > window_start
        ]
        
        count = len(self._memory_store[key])
        
        if count >= limit:
            return False, 0, window_seconds
        
        self._memory_store[key].append(now)
        return True, limit - count - 1, window_seconds
    
    async def check_burst(
        self,
        key: str,
        limit: int,
        window_seconds: int = 10,
    ) -> bool:
        """Check burst rate limit."""
        allowed, _, _ = await self.is_allowed(
            f"burst:{key}",
            limit,
            window_seconds,
        )
        return allowed


# Global rate limiter
_rate_limiter: Optional[RateLimiter] = None


def get_rate_limiter() -> RateLimiter:
    """Get the global rate limiter."""
    global _rate_limiter
    if _rate_limiter is None:
        _rate_limiter = RateLimiter()
    return _rate_limiter


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    FastAPI middleware for rate limiting.
    
    Adds headers:
    - X-RateLimit-Limit
    - X-RateLimit-Remaining
    - X-RateLimit-Reset
    - Retry-After (on 429)
    """
    
    # Paths to skip rate limiting
    SKIP_PATHS = [
        "/docs",
        "/redoc",
        "/openapi.json",
        "/health",
        "/metrics",
    ]
    
    async def dispatch(
        self,
        request: Request,
        call_next: Callable,
    ) -> Response:
        path = request.url.path
        
        # Skip certain paths
        if any(path.startswith(skip) for skip in self.SKIP_PATHS):
            return await call_next(request)
        
        # Get client identifier
        client_ip = request.client.host if request.client else "unknown"
        
        # Check for authenticated user (prioritize user ID over IP)
        user_id = None
        auth_header = request.headers.get("authorization", "")
        if auth_header.startswith("Bearer "):
            # In production, decode token to get user_id
            user_id = auth_header[7:20]  # Simple hash of token for demo
        
        rate_key = f"{user_id or client_ip}:{path}"
        
        # Get limits
        limit = RateLimitConfig.get_limit(path)
        burst_limit = RateLimitConfig.get_burst_limit(path)
        
        rate_limiter = get_rate_limiter()
        
        # Check burst limit first
        burst_ok = await rate_limiter.check_burst(rate_key, burst_limit)
        if not burst_ok:
            return Response(
                content='{"detail": "Too many requests (burst limit exceeded)"}',
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                headers={
                    "Content-Type": "application/json",
                    "Retry-After": "10",
                },
            )
        
        # Check rate limit
        allowed, remaining, reset = await rate_limiter.is_allowed(rate_key, limit)
        
        if not allowed:
            return Response(
                content='{"detail": "Rate limit exceeded"}',
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                headers={
                    "Content-Type": "application/json",
                    "X-RateLimit-Limit": str(limit),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(reset),
                    "Retry-After": str(reset),
                },
            )
        
        # Process request
        response = await call_next(request)
        
        # Add rate limit headers
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Reset"] = str(reset)
        
        return response
