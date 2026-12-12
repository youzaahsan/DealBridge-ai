import time
import hashlib
from typing import Optional, Tuple
from fastapi import Request
import redis
from app.core.config import settings
from app.core.exceptions import RateLimitException
from app.core.logging import security_logger, logger

# Atomic Lua script for sliding window rate limiting
# KEYS[1]: rate limit key
# ARGV[1]: window in seconds
# ARGV[2]: max requests allowed
# ARGV[3]: current timestamp (float)
# ARGV[4]: unique member id (timestamp or random)
SLIDING_WINDOW_LUA = """
local key = KEYS[1]
local window = tonumber(ARGV[1])
local max_requests = tonumber(ARGV[2])
local now = tonumber(ARGV[3])
local clear_before = now - window

-- Remove timestamps older than the window
redis.call('ZREMRANGEBYSCORE', key, 0, clear_before)

-- Count requests in current window
local current_requests = redis.call('ZCARD', key)

if current_requests < max_requests then
    redis.call('ZADD', key, now, ARGV[4])
    redis.call('EXPIRE', key, window + 1)
    return {1, max_requests - current_requests - 1, 0}
else
    -- Get earliest timestamp in window to compute retry-after
    local oldest = redis.call('ZRANGE', key, 0, 0, 'WITHSCORES')
    local retry_after = 1
    if #oldest >= 2 then
        retry_after = math.ceil(tonumber(oldest[2]) + window - now)
        if retry_after < 1 then retry_after = 1 end
    end
    return {0, 0, retry_after}
end
"""

class RateLimiter:
    def __init__(self):
        self._redis_client: Optional[redis.Redis] = None
        self._redis_available: bool = False
        self._init_redis()
        # In-memory fallback sliding window cache (for resilient fallback when Redis is offline)
        self._fallback_cache: dict[str, list[float]] = {}

    def _init_redis(self):
        if not settings.RATE_LIMIT_ENABLED:
            return
        storage_url = settings.RATE_LIMIT_STORAGE_URL or settings.REDIS_URL
        try:
            self._redis_client = redis.Redis.from_url(
                storage_url,
                decode_responses=True,
                socket_timeout=1.5,
                socket_connect_timeout=1.5
            )
            self._redis_client.ping()
            self._redis_available = True
            logger.info("Connected to Redis for rate limiting.")
        except Exception as e:
            self._redis_available = False
            security_logger.warning("Redis is unavailable for rate limiting: %s. Using bounded fallback.", str(e))

    def is_redis_connected(self) -> bool:
        if not self._redis_client:
            return False
        try:
            self._redis_client.ping()
            self._redis_available = True
            return True
        except Exception:
            self._redis_available = False
            return False

    def get_client_ip(self, request: Request) -> str:
        """Extract client IP, taking into account trusted proxy headers."""
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            # First IP in the list is the client IP
            client_ip = forwarded.split(",")[0].strip()
            if client_ip:
                return client_ip
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip.strip()
        if request.client and request.client.host:
            return request.client.host
        return "127.0.0.1"

    def _check_fallback(self, key: str, max_limit: int, window: int) -> Tuple[bool, int, int]:
        """In-memory sliding window fallback when Redis is unreachable."""
        now = time.time()
        clear_before = now - window
        timestamps = self._fallback_cache.get(key, [])
        timestamps = [t for t in timestamps if t > clear_before]
        
        if len(timestamps) < max_limit:
            timestamps.append(now)
            self._fallback_cache[key] = timestamps
            remaining = max_limit - len(timestamps)
            return True, remaining, 0
        else:
            self._fallback_cache[key] = timestamps
            earliest = timestamps[0]
            retry_after = max(1, int(earliest + window - now))
            return False, 0, retry_after

    def check_rate_limit(
        self,
        category: str,
        identifier: str,
        max_requests: int,
        window: int,
        fail_closed: bool = False
    ) -> None:
        """
        Check rate limit atomically.
        If fail_closed is True (e.g. for login or sensitive security operations) and Redis is down,
        it will enforce bounded security fallback or reject if configured.
        """
        if not settings.RATE_LIMIT_ENABLED:
            return

        # Sanitize and hash identifier for privacy
        ident_hash = hashlib.sha256(identifier.strip().lower().encode("utf-8")).hexdigest()[:16]
        redis_key = f"rl:{category}:{ident_hash}"

        allowed = True
        remaining = max_requests
        retry_after = 60

        connected = self.is_redis_connected()

        if connected and self._redis_client:
            try:
                now = time.time()
                member_id = f"{now}-{time.time_ns()}"
                res = self._redis_client.eval(
                    SLIDING_WINDOW_LUA,
                    1,
                    redis_key,
                    window,
                    max_requests,
                    now,
                    member_id
                )
                allowed = bool(res[0])
                remaining = int(res[1])
                retry_after = int(res[2])
            except Exception as e:
                security_logger.error("Error executing Redis rate-limit script: %s", str(e))
                if fail_closed:
                    security_logger.critical("Fail-closed active for sensitive op [%s]. Blocking request.", category)
                    raise RateLimitException("Security rate limiting temporarily unavailable. Try again shortly.", 30)
                allowed, remaining, retry_after = self._check_fallback(redis_key, max_requests, window)
        else:
            # Redis is not available
            security_logger.warning("Redis offline for rate-limit check on category: %s", category)
            if fail_closed:
                # For sensitive ops with no Redis, use bounded fallback rather than completely open
                allowed, remaining, retry_after = self._check_fallback(redis_key, max_requests, window)
            else:
                allowed, remaining, retry_after = self._check_fallback(redis_key, max_requests, window)

        if not allowed:
            security_logger.warning(
                "Rate limit exceeded: category=%s ident_prefix=%s retry_after=%ds",
                category,
                ident_hash[:6],
                retry_after
            )
            raise RateLimitException(
                detail=f"Rate limit exceeded for {category}. Try again in {retry_after} seconds.",
                retry_after=retry_after
            )

rate_limiter = RateLimiter()
