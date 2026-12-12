# Troubleshooting

## Application does not start

- Confirm dependencies: `pip install -r requirements.txt`.
- Start from the project root so `app.main:app` and `app/static` resolve correctly.
- Check `DATABASE_URL`; the default creates/uses `dealbridge.db` in the working directory.
- Check the terminal logs. Unhandled request errors are logged with exception information by the global handler.

## Redis warnings or rate-limit errors

If Redis is offline, the app logs a security warning and uses an in-memory fallback. Start Redis at the configured `REDIS_URL`, set `RATE_LIMIT_STORAGE_URL`, or (only for controlled development) set `RATE_LIMIT_ENABLED=false`.

The fallback is process-local; restarting the server clears it. Repeated login, AI, product-search, offer, registration, or password-reset calls may return HTTP 429. Observe the `Retry-After` header before retrying.

## Authentication fails

- Supply the JWT in `Authorization: Bearer <token>` or log in to obtain the cookie.
- Confirm the token has not passed the configured lifetime (one day by default).
- Ensure `SECRET_KEY` has not changed since the token was issued.
- Inactive accounts cannot authenticate.

## Database or migration issue

- For local SQLite, verify the process can write the directory containing `dealbridge.db`.
- If schema changes are expected, inspect `alembic/versions/` and run `alembic upgrade head` with correct environment variables.
- The app also creates its ORM tables at startup; do not assume migration execution is the only schema action.

## Product, offer, or order rejected

- Product creation requires an existing category; fetch `GET /categories` first.
- Sellers may only submit offers for their own in-stock products and cannot offer on their own buyer request.
- A buyer can only accept the offer associated with their request.
- Orders require the buyer from the deal and sufficient remaining stock.
- Status changes must be in the defined order-transition table unless made by an admin.

## Payment webhook rejected

The event amount must equal the order total and the idempotency key must be new. The implemented signature accepts the HMAC SHA-256 of the order ID using `SECRET_KEY`, or `mock-valid-sig` for test convenience. It is not a provider SDK endpoint.

## Tests fail unexpectedly

Run `pytest` from the project root. If limits persist across tests, check whether another local process shares the in-memory limiter; the test suite has fixtures designed for isolated SQLite transactions.
