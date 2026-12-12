# Rate Limiting

## Mechanism

`app/core/rate_limit.py` implements a sliding-window limiter. When Redis is reachable, an atomic Lua script removes expired timestamps, counts the sorted set, adds an accepted request, and calculates retry time. When Redis is unavailable, the process uses a bounded in-memory timestamp list as a fallback.

On limit breach, the API returns HTTP 429 with a `Retry-After` header and JSON `detail` plus `retry_after` fields.

## Configured policies

| Category | Default policy | Identifier |
| --- | --- | --- |
| Registration | 5/hour | Client IP |
| Login (account) | 5/15 minutes | Normalized email |
| Login (IP) | 20/15 minutes | Client IP |
| Forgot/reset password | 3/15 minutes | IP and/or normalized email as routed |
| Change password | 5/5 minutes | Authenticated user ID |
| AI endpoints | 10/minute | Authenticated user ID |
| Offer creation/counter | 10/minute | Authenticated user ID |
| General checked endpoints | 60/minute | Authenticated user ID |
| Product search | 60/minute | Client IP |

The matching settings are available in `app/core/config.py`. `RATE_LIMIT_ENABLED=false` disables the limiter.

## Operational notes

- Login, registration, and reset calls pass `fail_closed=True`, but the implementation still applies an in-memory fallback if Redis is offline.
- In-memory fallback state is local to one process and disappears on restart; it is not shared by multiple application workers.
- The client IP method uses `X-Forwarded-For`, then `X-Real-IP`, then socket address. Deploy only behind a proxy configuration that sanitizes these headers.
- Tests exercise AI, login, and core rate-limiter threshold behavior.
