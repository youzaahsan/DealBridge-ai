# Project Structure

```text
.
├── app/
│   ├── ai/                  # Rule-based analyser, comparison, negotiation, guardrails
│   ├── api/                 # API routers and server-rendered web routes
│   ├── core/                # Settings, security, permissions, limits, exceptions, logging
│   ├── database/
│   │   ├── connection.py    # SQLAlchemy engine and session dependency
│   │   └── models/          # ORM entities
│   ├── schemas/             # Pydantic request and response models
│   ├── services/            # Business workflows, notification/audit, demo seed data
│   ├── static/              # CSS and hero image
│   ├── templates/           # Jinja2 pages
│   └── main.py              # FastAPI application entry point
├── alembic/                 # Migration environment and initial schema migration
├── tests/                   # Unit, integration, security, and end-to-end coverage
├── dealbridge.db            # Local SQLite database in this checkout
├── requirements.txt         # Runtime and test dependencies
└── seed_demo.py             # Idempotent demo seller and product seeder
```

## Route modules

`routes_auth`, `routes_users`, `routes_products`, `routes_requests`, `routes_offers`, `routes_deals`, `routes_orders`, `routes_payments`, `routes_delivery`, `routes_reviews`, `routes_disputes`, `routes_notifications`, `routes_ai`, and `routes_admin` expose JSON endpoints. `routes_web` renders the HTML pages.

## Test groups

- `tests/unit/`: matching, commission, order state transitions, and limiter behavior.
- `tests/integration/`: authentication, products, requests, offers, deals/orders, payments/delivery, reviews/disputes, and web pages.
- `tests/security/`: RBAC, invalid JWT handling, rate limiting, and IDOR/privacy checks.
- `tests/e2e/`: full marketplace flow and inventory oversell protection.

`__pycache__` and `.pytest_cache` files are generated artifacts, not source modules.
