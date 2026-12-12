# Architecture

## High-level design

DealBridge AI is a single FastAPI application. It serves Jinja2 HTML pages, static assets, and JSON APIs from the same process. The JSON routers are mounted twice: directly at the application root and beneath `/api/v1`.

```mermaid
flowchart TD
    Browser[Browser] --> Pages[Jinja2 page routes]
    Browser --> API[FastAPI JSON routes]
    API --> Permissions[JWT / ownership dependencies]
    API --> Services[Marketplace services]
    Services --> ORM[SQLAlchemy ORM]
    ORM --> DB[(SQLite by default / configured database)]
    Services --> AI[Deterministic AI helpers]
    API --> RL[Rate limiter]
    RL --> Redis[(Redis when available)]
    RL --> Fallback[In-memory fallback]
```

## Application layers

| Layer | Location | Responsibility |
| --- | --- | --- |
| Application | `app/main.py` | Lifespan, middleware, static mount, routers, exception handlers |
| Routes | `app/api/` | HTTP validation, dependency injection, page rendering |
| Schemas | `app/schemas/` | Pydantic request and response contracts |
| Services | `app/services/` | Marketplace state changes, audit events, notifications, queries |
| AI | `app/ai/` | Local requirement parsing, negotiation advice, product comparison |
| Core | `app/core/` | Settings, security, permissions, rate limiting, logging, exceptions |
| Data | `app/database/` | Engine, session dependency, SQLAlchemy entities |

## Request lifecycle

```mermaid
sequenceDiagram
    participant C as Client
    participant R as FastAPI route
    participant P as Permission/rate limit
    participant S as Service
    participant D as Database
    C->>R: Request
    R->>P: Validate identity and applicable limit
    P-->>R: User or HTTP error
    R->>S: Validated schema and session
    S->>D: Read/write ORM entities
    S-->>R: Domain entity or error
    R-->>C: Pydantic JSON or HTML response
```

## Persistence and startup

`app.database.connection` creates the SQLAlchemy engine from `DATABASE_URL`; SQLite connections enable foreign keys. During application startup, `Base.metadata.create_all()` runs, then categories and demo products are seeded when empty. Alembic is also configured and includes an initial migration.

## Cross-cutting behavior

- Authentication dependencies read a JWT from a Bearer header or the configured access-token cookie.
- Most mutations call a service which records an `AuditLog`; several also create in-app `Notification` records.
- Domain, validation, rate-limit, and unexpected errors are normalized by handlers in `app/main.py`.
- Logging is configured to write INFO-level output to standard output. There is no external log sink configuration in the repository.

## External integrations

Redis is used only as the preferred rate-limit store. The code falls back to process-memory tracking if Redis is unavailable. No external AI provider, email sender, payment gateway SDK, courier API, object storage provider, or analytics service is implemented.
