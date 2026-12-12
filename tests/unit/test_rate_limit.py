import pytest
from app.core.rate_limit import RateLimiter
from app.core.exceptions import RateLimitException

def test_rate_limiter_allows_under_limit():
    limiter = RateLimiter()
    ident = "user_test_under_limit"
    # Max 3 requests in 60s
    for _ in range(3):
        limiter.check_rate_limit("test_cat", ident, max_requests=3, window=60)
    # Reaching 3 is allowed

def test_rate_limiter_blocks_over_limit():
    limiter = RateLimiter()
    ident = "user_test_over_limit"
    for _ in range(3):
        limiter.check_rate_limit("test_block", ident, max_requests=3, window=60)
    
    # 4th request must trigger RateLimitException with retry_after
    with pytest.raises(RateLimitException) as exc_info:
        limiter.check_rate_limit("test_block", ident, max_requests=3, window=60)

    assert exc_info.value.status_code == 429
    assert exc_info.value.retry_after > 0
    assert "headers" in dir(exc_info.value)
    assert "Retry-After" in exc_info.value.headers

def test_rate_limiter_distinct_identities():
    limiter = RateLimiter()
    # 2 requests for ident_a
    limiter.check_rate_limit("test_distinct", "ident_a", max_requests=2, window=60)
    limiter.check_rate_limit("test_distinct", "ident_a", max_requests=2, window=60)
    
    # ident_b should still be allowed
    limiter.check_rate_limit("test_distinct", "ident_b", max_requests=2, window=60)
