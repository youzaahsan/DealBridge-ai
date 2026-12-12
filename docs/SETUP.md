# Setup

## Prerequisites

- Python capable of installing the versions in `requirements.txt`.
- Optional: Redis, for distributed rate-limit storage.
- Optional: PostgreSQL, if `DATABASE_URL` is changed from its SQLite default.

The repository does not specify or enforce a particular Python version. Use a version compatible with the listed FastAPI, Pydantic, SQLAlchemy, and pytest releases.

## Install dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configure environment

Settings are Pydantic settings in `app/core/config.py`. They can be set as environment variables or placed in a UTF-8 `.env` file. No `.env.example` is currently committed.

| Setting | Default | Purpose |
| --- | --- | --- |
| `PROJECT_NAME` | `DealBridge AI` | OpenAPI/app title |
| `ENVIRONMENT` | `development` | Environment label |
| `DEBUG` | `true` | Debug setting |
| `API_V1_STR` | `/api/v1` | Configured API prefix value |
| `SECRET_KEY` | Development value | JWT signing and webhook HMAC secret |
| `JWT_ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | Token lifetime |
| `DATABASE_URL` | `sqlite:///./dealbridge.db` | SQLAlchemy database URL |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis rate-limit URL |
| `RATE_LIMIT_STORAGE_URL` | unset | Optional override for the rate-limit store |
| `RATE_LIMIT_ENABLED` | `true` | Enables limiter checks |
| `MARKETPLACE_COMMISSION_RATE` | `0.03` | Deal commission rate |
| `AI_ENABLED` | `true` | AI setting; not used to switch execution in current routes |
| `AI_PROVIDER` | `rule_based` | Documents intended provider selection; current analyser remains local |
| `AI_API_KEY` | unset | Reserved; no provider call is implemented |
| `AI_REQUEST_TIMEOUT` | `10` | Reserved; no provider call is implemented |
| `UPLOAD_DIR` | `uploads` | Reserved; upload endpoints are not implemented |
| `MAX_UPLOAD_SIZE_BYTES` | `5242880` | Reserved upload limit |
| `ALLOWED_IMAGE_TYPES` | JPEG, PNG, WebP | Reserved upload types |
| `COOKIE_NAME` | `dealbridge_access_token` | Login cookie name |
| `COOKIE_SECURE` | `false` | Secure-cookie flag |
| `COOKIE_HTTPONLY` | `true` | HTTP-only-cookie flag |
| `COOKIE_SAMESITE` | `lax` | SameSite cookie policy |
| `CORS_ORIGINS` | `[*]` | Allowed CORS origins |

Rate-limit thresholds are also configurable: `LOGIN_*`, `REGISTER_*`, `FORGOT_PASSWORD_*`, `AI_*`, `OFFER_*`, `GENERAL_*`, and `ANONYMOUS_SEARCH_*` max/window pairs.

## Start the server

```powershell
uvicorn app.main:app --reload
```

Open the UI at `http://127.0.0.1:8000/`. API schema pages are at `/docs` and `/api/v1/docs`.

## Database and demo data

At startup, the app creates tables and seeds categories plus demo marketplace products when the database is empty. To seed deliberately:

```powershell
python seed_demo.py
```

The script is designed to avoid duplicating the demo sellers and products it manages.

## Migrations

An initial Alembic migration is committed. With the intended environment active:

```powershell
alembic upgrade head
```

The application still calls `Base.metadata.create_all()` at startup, so migrations are available but not the sole schema-creation mechanism in the current implementation.
