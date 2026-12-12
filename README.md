<div align="center">

# DealBridge AI

**A FastAPI marketplace where buyers post requirements, sellers respond with offers, and accepted offers become tracked deals and orders.**

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic_v2-E92063?style=flat&logo=pydantic&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy_2-D71F00?style=flat&logo=sqlalchemy&logoColor=white)
![Alembic](https://img.shields.io/badge/Alembic-6BA81E?style=flat)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat&logo=sqlite&logoColor=white)
![Redis](https://img.shields.io/badge/Redis_(optional)-DC382D?style=flat&logo=redis&logoColor=white)
![JWT](https://img.shields.io/badge/JWT-000000?style=flat&logo=jsonwebtokens&logoColor=white)
![Jinja2](https://img.shields.io/badge/Jinja2-B41717?style=flat&logo=jinja&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=flat&logo=pytest&logoColor=white)

[Overview](#overview) · [Features](#key-features) · [Workflow](#marketplace-workflow) · [Architecture](#architecture) · [Installation](#installation) · [API](#api-overview) · [Testing](#testing) · [Roadmap](#roadmap)

</div>

---

## Overview

DealBridge AI is a server-rendered web application with a JSON API. Instead of only browsing fixed listings, a buyer can describe what they need in plain language ("iPhone 15, 256 GB, around 250k, Karachi"). The platform turns that text into a structured requirement, scores active products against it, and lets sellers answer with offers. Buyer and seller can then negotiate on the offer, and when the buyer accepts, the platform snapshots the agreed terms into a deal, records the marketplace commission, and carries the transaction through order, payment record, delivery tracking, reviews, and disputes.

A few facts that shape how to read the rest of this document:

- **One account, both roles.** Every registered user can post buyer requirements and list products as a seller. There is no separate seller onboarding step.
- **The "AI" is local and deterministic.** Requirement analysis, product matching, product comparison, and negotiation advice are rule-based Python. No external model provider (OpenAI, Gemini, etc.) is called anywhere in the code. See [AI Functionality](#ai-functionality).
- **No payment gateway or courier integration.** Payments and deliveries are recorded and tracked inside the application. See [Marketplace Workflow](#marketplace-workflow) for exactly what is and is not implemented.
- **Currency is PKR**, stored on deals, orders, and payments.

## Key Features

| Area | What is implemented |
| --- | --- |
| Accounts | Registration, login (JWT via Bearer header or HTTP-only cookie), logout, password change, password-reset token flow, profile update |
| Catalog | 15 seeded categories, product listings with images, key/value attributes, stock, condition, warranty, location, delivery options; archive instead of hard delete |
| Search | Keyword, category, brand, condition, location, price range, in-stock filter, sorting (newest, price ascending, price descending), pagination |
| Buyer requests | Natural-language requirement text, automatic extraction of brand, model, condition, budget, and location, structured data stored as JSON |
| Matching | Weighted, explainable scoring of active products against a request; per-factor scores and human-readable reasons stored per match |
| Offers and negotiation | Seller offers on their own products, counter-offers from either party, negotiation messages, immutable offer history |
| Deals and orders | Deal snapshot on acceptance, order creation from a deal with idempotency and stock decrement, validated order status transitions |
| Commission | Configurable commission (default 3%) calculated at acceptance and stored on the deal and in a dedicated commission record |
| Payments and delivery | Payment records (cash on delivery, bank transfer, online), webhook endpoint with idempotency and amount checks, delivery tracking updated by the seller |
| Trust and safety | Reviews limited to delivered or completed orders, disputes resolved by an admin, audit log of significant actions |
| Notifications | In-app notifications for offers, counters, acceptance, orders, payments, delivery, reviews, and disputes |
| Dashboards | Server-rendered buyer, seller, and admin views, plus a combined dashboard with buyer/seller role switching |
| Protection | bcrypt password hashing, role and ownership checks, private minimum-price redaction, Redis-backed sliding-window rate limiting with in-memory fallback |

## Screenshots

The repository contains one UI image: the hero visual used on the landing page. No captured application screenshots are committed yet.

<div align="center">

<img src="app/static/images/hero_procurement_visual.png" alt="DealBridge AI landing page hero visual" width="720">

<sub>Landing page hero visual (<code>app/static/images/hero_procurement_visual.png</code>)</sub>

</div>

## Marketplace Workflow

```mermaid
sequenceDiagram
    autonumber
    actor B as Buyer
    participant P as DealBridge AI
    actor S as Seller
    actor A as Admin

    B->>P: Register and log in
    B->>P: Post requirement in plain language
    P->>P: Analyse text and score active products
    P-->>B: Ranked matches with reasons
    S->>P: Browse open buyer requests
    S->>P: Submit offer for own product
    P-->>B: Notification: new offer
    B->>P: Counter, message, or reject
    S->>P: Counter or message
    B->>P: Accept offer
    P->>P: Create deal snapshot and record commission
    P-->>S: Notification: offer accepted
    B->>P: Place order from deal (stock reserved)
    B->>P: Record payment
    S->>P: Update delivery and order status
    P-->>B: Notifications for each update
    B->>P: Review seller after delivery
    B-->>A: Open dispute if needed
    A->>P: Resolve dispute
```

### Step-by-step status

| # | Step | Status | Notes |
| --- | --- | --- | --- |
| 1 | Buyer registers and logs in | Implemented | Email, password, full name required. Accounts are created active and verified; there is no email verification step. |
| 2 | Buyer searches products or posts a requirement | Implemented | Public product search plus `POST /buyer-requests`, which runs the requirement analyser and then the matching engine. |
| 3 | Matching sellers discover buyer requirements | Partially implemented | Matches are computed from the buyer's side and stored with each product's seller. Sellers can list open requests through `GET /buyer-requests` and see them on their dashboard. There is no push notification to a seller when a matching request is posted. |
| 4 | Sellers submit offers | Implemented | Seller must own the product, the request must be open, and stock must cover the quantity. Limited to 10 offer actions per minute per user. |
| 5 | Buyer and seller negotiate | Implemented | Counter-offers, free-text messages with optional proposed price, and a full history. A rule-based assistant can suggest accept or counter. |
| 6 | Buyer accepts an offer | Implemented | Only the buyer (or an admin) can accept. The buyer request moves to `deal_closed`. |
| 7 | Deal and order are created | Implemented | Accepting creates the deal. The buyer then creates the order from the deal; the call is idempotent per deal and per optional idempotency key, and decrements stock. |
| 8 | Commission is calculated and recorded | Implemented | See the formula below. |
| 9 | Payment and delivery are managed | Partially implemented | Payment and delivery state is stored and updated inside the app. There is no payment processor, escrow, or courier integration. |
| 10 | Users receive notifications | Implemented (in-app only) | Stored in the database, exposed through the API, and shown on dashboards. No email, SMS, or push delivery. |

### Commission calculation

The rate comes from `MARKETPLACE_COMMISSION_RATE` (default `0.03`). The commission applies to the item subtotal (offered price multiplied by quantity), not to the delivery cost.

```text
subtotal            = offered_price x quantity
total_amount        = subtotal + delivery_cost
commission_amount   = round(subtotal x commission_rate, 2)
seller_payout       = total_amount - commission_amount

Example: 100,000 x 1 with 500 delivery at 3%
         commission = 3,000   total = 100,500   seller payout = 97,500
```

All money fields use `Decimal`/`Numeric`, and the deal stores the rate and amounts as an immutable snapshot.

### Lifecycle states

```mermaid
stateDiagram-v2
    direction LR
    state "Offer" as O {
        [*] --> pending
        pending --> countered
        countered --> countered
        pending --> rejected
        countered --> rejected
        pending --> accepted
        countered --> accepted
    }
```

```mermaid
stateDiagram-v2
    direction LR
    [*] --> pending
    pending --> confirmed
    pending --> cancelled
    pending --> failed
    confirmed --> processing
    confirmed --> cancelled
    processing --> shipped
    processing --> cancelled
    shipped --> delivered
    shipped --> returned
    delivered --> completed
    delivered --> returned
    returned --> refunded
```

Order transitions follow the table above for buyers and sellers; an admin is not restricted by it. Cancelling an order returns the reserved stock. Delivery updates made by the seller also move the order to `shipped` or `delivered`.

## Architecture

DealBridge AI is a single FastAPI process that serves HTML pages, static assets, and JSON endpoints. Code follows a route, service, model layering.

```mermaid
flowchart TD
    Browser["Browser"] --> Pages["Jinja2 page routes"]
    Browser --> API["JSON API routers"]
    Pages --> Services
    API --> Deps["Auth and permission dependencies"]
    API --> RL["Rate limiter"]
    Deps --> Services["Service layer"]
    Services --> AI["Rule-based AI helpers"]
    Services --> ORM["SQLAlchemy ORM"]
    Services --> Notify["Notification and audit services"]
    Notify --> ORM
    ORM --> DB[("SQLite by default<br/>or configured database")]
    RL --> Redis[("Redis, when reachable")]
    RL --> Mem["In-memory fallback"]
```

| Layer | Location | Responsibility |
| --- | --- | --- |
| Application | `app/main.py` | App factory, lifespan startup (table creation and seeding), CORS, static mount, router registration, exception handlers |
| Routes | `app/api/` | HTTP contracts, dependency injection, HTML page rendering |
| Schemas | `app/schemas/` | Pydantic v2 request and response models |
| Services | `app/services/` | Business rules, state transitions, notifications, audit events, seeding |
| AI helpers | `app/ai/` | Requirement analyser, negotiation assistant, product comparison, input guardrails |
| Core | `app/core/` | Settings, JWT and password security, permissions, rate limiting, logging, exceptions, enums |
| Data | `app/database/` | Engine and session, SQLAlchemy models |

**Frontend.** Server-rendered Jinja2 templates with a project stylesheet (`dealbridge.css`) and a motion script (`dealbridge_motion.js`). Pages call the JSON API with inline `fetch` calls. Tailwind (play CDN), GSAP (jsDelivr), and Google Fonts are loaded from CDNs, so the UI needs internet access in the browser. There is no Node build step.

**Backend.** FastAPI with synchronous route handlers and service functions. The JSON routers are registered twice: at the root (for example `/auth/login`) and under `/api/v1` (for example `/api/v1/auth/login`). HTML routes are registered at the root only.

**Error handling.** Domain errors derive from a common `DealBridgeException` and map to 400, 401, 403, 404, 409, and 429 responses. Validation failures return 422 with details, and unhandled exceptions are logged and returned as a generic 500 without internals.

**Background work.** None. There are no task queues or scheduled workers; notifications and audit records are written synchronously during the request.

### Database design

```mermaid
erDiagram
    USER ||--o| USER_PROFILE : has
    USER ||--o{ PRODUCT : lists
    USER ||--o{ BUYER_REQUEST : posts
    CATEGORY ||--o{ PRODUCT : groups
    CATEGORY ||--o{ BUYER_REQUEST : classifies
    PRODUCT ||--o{ PRODUCT_IMAGE : has
    PRODUCT ||--o{ PRODUCT_ATTRIBUTE : has
    BUYER_REQUEST ||--o{ MATCH_RESULT : scored_as
    PRODUCT ||--o{ MATCH_RESULT : scored_in
    BUYER_REQUEST ||--o{ OFFER : receives
    PRODUCT ||--o{ OFFER : offered_in
    OFFER ||--o{ OFFER_HISTORY : records
    OFFER ||--o{ NEGOTIATION_MESSAGE : contains
    OFFER ||--o| DEAL : accepted_as
    DEAL ||--o| ORDER : becomes
    DEAL ||--o| COMMISSION : earns
    ORDER ||--o{ ORDER_ITEM : contains
    ORDER ||--o| PAYMENT : paid_by
    PAYMENT ||--o{ PAYMENT_EVENT : logs
    ORDER ||--o| DELIVERY : shipped_by
    ORDER ||--o{ REVIEW : reviewed_in
    ORDER ||--o{ DISPUTE : disputed_in
    USER ||--o{ NOTIFICATION : receives
    USER ||--o{ AUDIT_LOG : triggers
```

The initial Alembic migration and the ORM models define 24 tables. Notable design choices: a unique constraint ties one deal to one offer and one order to one deal; reviews are unique per order and reviewer with a 1 to 5 rating check; foreign keys are enforced on SQLite; and deals carry their own copy of the product title, SKU, prices, and commission so later product edits do not change agreed terms.

### Authentication and authorization

- Passwords are hashed with bcrypt (12 rounds). Registration and password changes require at least 8 characters with upper case, lower case, and a number or special character.
- Login returns an HS256 JWT (default lifetime 24 hours) and also sets an HTTP-only cookie. Protected routes accept either `Authorization: Bearer <token>` or the cookie.
- Authorization uses two flags on the user: `is_seller` (true for every registered account) and `is_admin`. Admin routes use a `require_admin` dependency; resource routes check that the caller is a participant or owner.
- There is no admin sign-up path. Administrator accounts must be set up directly in the database.

## Technology Stack

| Area | Implementation |
| --- | --- |
| Language | Python (the repository does not pin a version) |
| Web framework | FastAPI, served with Uvicorn |
| Validation and settings | Pydantic v2, pydantic-settings |
| Persistence | SQLAlchemy 2, Alembic |
| Database | SQLite by default; any SQLAlchemy URL can be configured, and `psycopg-binary` is included for PostgreSQL |
| Rate limiting | Redis sliding window (Lua script) with in-memory fallback |
| Security | bcrypt, PyJWT |
| Templating and UI | Jinja2, custom CSS and JavaScript, Tailwind and GSAP via CDN |
| Testing | pytest, FastAPI `TestClient`, in-memory SQLite |

## Project Structure

```text
.
├── app/
│   ├── main.py                     # App setup, lifespan, routers, exception handlers
│   ├── ai/
│   │   ├── analyzer.py             # Natural-language requirement parser
│   │   ├── negotiation_assistant.py
│   │   ├── comparison_assistant.py
│   │   └── guardrails.py           # Prompt sanitising and private-field scrubbing
│   ├── api/
│   │   ├── routes_auth.py          # Register, login, logout, password reset
│   │   ├── routes_users.py         # Profile and password change
│   │   ├── routes_products.py      # Categories and product CRUD/search
│   │   ├── routes_requests.py      # Buyer requests and matching
│   │   ├── routes_offers.py        # Offers, counters, messages, accept/reject
│   │   ├── routes_deals.py
│   │   ├── routes_orders.py
│   │   ├── routes_payments.py      # Payment records and webhook
│   │   ├── routes_delivery.py
│   │   ├── routes_reviews.py
│   │   ├── routes_disputes.py
│   │   ├── routes_notifications.py
│   │   ├── routes_ai.py            # AI assistant endpoints
│   │   ├── routes_admin.py         # Analytics, audit logs, user status
│   │   └── routes_web.py           # Server-rendered HTML pages
│   ├── core/                       # config, constants, security, permissions,
│   │                               # rate_limit, exceptions, logging
│   ├── database/
│   │   ├── connection.py           # Engine, session factory, get_db
│   │   └── models/                 # users, products, buyer_requests, offers, deals,
│   │                               # orders, payments, delivery, reviews, disputes,
│   │                               # notifications, audit
│   ├── schemas/                    # Pydantic request/response models
│   ├── services/                   # Business logic (matching, offers, deals/orders,
│   │                               # payments, delivery, disputes, reviews, auth,
│   │                               # notifications, audit, admin, demo seeding)
│   ├── static/                     # css/, js/, images/
│   └── templates/                  # Jinja2 pages
├── alembic/                        # Migration environment and initial schema
├── alembic.ini
├── docs/                           # Detailed topic documentation (see below)
├── tests/                          # unit, integration, security, e2e
├── seed_demo.py                    # Idempotent demo data seeding
├── requirements.txt
└── README.md
```

The `docs/` folder holds deeper write-ups: `ARCHITECTURE`, `API`, `AUTHENTICATION`, `DATABASE`, `SECURITY`, `RATE_LIMITING`, `AI_FEATURES`, `MARKETPLACE`, `SEARCH_AND_FILTERS`, `BUYER_GUIDE`, `SELLER_GUIDE`, `SETUP`, `DEVELOPMENT`, `TESTING`, `DEPLOYMENT`, `TROUBLESHOOTING`, `ROADMAP`, `CONTRIBUTING`, and `CHANGELOG`.

## Installation

### Prerequisites

- Python 3 with `pip` and `venv`. The repository does not pin a Python version; use one that can install the versions in `requirements.txt`.
- Git.
- Optional: Redis (shared rate-limit state) and PostgreSQL (instead of SQLite).
- A browser with internet access, because the UI loads Tailwind, GSAP, and fonts from CDNs.

### Clone and install

```bash
git clone https://github.com/<your-username>/<your-repository>.git
cd <your-repository>
```

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Environment configuration

Settings are read from environment variables and an optional `.env` file in the project root. No `.env.example` is committed. Every setting has a development default, so the app starts without a `.env`, but you should set your own values before exposing it anywhere.

```env
# Required for anything beyond local experimentation
SECRET_KEY=replace-with-a-long-random-secret
DATABASE_URL=sqlite:///./dealbridge.db

# Optional
REDIS_URL=redis://localhost:6379/0
MARKETPLACE_COMMISSION_RATE=0.03
COOKIE_SECURE=false
CORS_ORIGINS=["http://127.0.0.1:8000"]
```

| Variable | Default | Purpose |
| --- | --- | --- |
| `SECRET_KEY` | Insecure development value | Signs JWTs and is used for webhook HMAC |
| `DATABASE_URL` | `sqlite:///./dealbridge.db` | SQLAlchemy connection URL |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | Token lifetime |
| `REDIS_URL` / `RATE_LIMIT_STORAGE_URL` | `redis://localhost:6379/0` / unset | Rate-limit store |
| `RATE_LIMIT_ENABLED` | `true` | Turns rate limiting on or off |
| `MARKETPLACE_COMMISSION_RATE` | `0.03` | Commission on deal subtotal |
| `COOKIE_SECURE` | `false` | Set to `true` behind HTTPS |
| `CORS_ORIGINS` | `["*"]` | JSON list of allowed origins |

Rate-limit thresholds (`LOGIN_*`, `REGISTER_*`, `FORGOT_PASSWORD_*`, `AI_*`, `OFFER_*`, `GENERAL_*`, `ANONYMOUS_SEARCH_*`) are also configurable; see [docs/SETUP.md](docs/SETUP.md). The `AI_ENABLED`, `AI_PROVIDER`, `AI_API_KEY`, `AI_REQUEST_TIMEOUT`, and upload-related settings exist in the configuration file but are not wired to any external provider or upload feature.

### Database setup

**Default (SQLite, no extra steps).** On startup the app creates any missing tables, seeds the 15 categories, and seeds demo sellers and products when the database is empty.

**Seed demo data explicitly** (safe to repeat; it does not duplicate what it manages):

```bash
python seed_demo.py
```

Demo sellers use `@dealbridge.ai` addresses and a shared demo password defined in `app/services/demo_seed_service.py`. Change or remove them before any public deployment.

**Migrations with Alembic.** An initial migration is included, and Alembic reads `DATABASE_URL` from the application settings:

```bash
alembic upgrade head
```

Because the application also calls `create_all()` at startup, run migrations against a fresh database before the first server start, or treat startup creation as the schema source in development. See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

**PostgreSQL.** Set `DATABASE_URL` to a PostgreSQL URL, for example `postgresql+psycopg://<user>:<password>@localhost:5432/dealbridge`. The driver is installed through `psycopg-binary`; the test suite itself runs on SQLite.

### Run the application

Start the server from the project root (static files are resolved relative to it):

```bash
uvicorn app.main:app --reload
```

| URL | Content |
| --- | --- |
| `http://127.0.0.1:8000/` | Web application |
| `http://127.0.0.1:8000/docs` | Interactive API documentation |
| `http://127.0.0.1:8000/api/v1/docs` | Documentation for the `/api/v1` mount |

If Redis is not running, the app logs a warning and uses an in-memory rate-limit fallback.

## API Overview

All routers are available at the root and under `/api/v1`. Send `Authorization: Bearer <token>` or use the login cookie. Full request and response details are in [docs/API.md](docs/API.md) and the generated `/docs` page.

| Group | Endpoints | Access |
| --- | --- | --- |
| Auth | `POST /auth/register`, `/auth/login`, `/auth/logout`, `/auth/forgot-password`, `/auth/reset-password` | Public |
| Users | `GET` / `PATCH /users/me`, `POST /users/me/change-password` | Authenticated |
| Catalog | `GET /categories`, `GET /products`, `GET /products/{id}` | Public |
| Products | `POST /products`, `PATCH` / `DELETE /products/{id}` | Seller, owner, or admin |
| Buyer requests | `POST /buyer-requests`, `GET /buyer-requests`, `GET /buyer-requests/{id}`, `POST /buyer-requests/{id}/match` | Authenticated (single read is currently open) |
| Offers | `POST /offers`, `GET /offers/{id}`, `POST /offers/{id}/counter`, `/message`, `/reject`, `/accept` | Seller creates; participants negotiate; buyer accepts |
| Deals | `GET /deals`, `GET /deals/{id}` | Participants or admin |
| Orders | `POST /orders`, `GET /orders`, `GET /orders/{id}`, `PATCH /orders/{id}/status` | Participants or admin |
| Payments | `POST /payments`, `POST /payments/webhook` | Buyer or admin; webhook is signature-based |
| Delivery | `PATCH /delivery/{id}` | Seller or admin |
| Reviews | `POST /reviews` | Order participants |
| Disputes | `POST /disputes`, `PATCH /disputes/{id}/resolve` | Participants; admin resolves |
| Notifications | `GET /notifications`, `PATCH /notifications/{id}/read`, `POST /notifications/read-all` | Authenticated |
| AI assistants | `POST /ai/analyze-requirement`, `/ai/negotiate-assistant`, `/ai/compare-products` | Authenticated, 10 per minute |
| Admin | `GET /admin/analytics`, `/admin/audit-logs`, `/admin/users`, `PATCH /admin/users/{id}/status` | Admin |

Product search accepts `q`, `category_id`, `brand`, `condition`, `location`, `min_price`, `max_price`, `in_stock_only`, `sort_by`, `page`, and `page_size` (1 to 100). It returns a plain list rather than a pagination envelope.

**Web pages** (HTML, root only): `/`, `/login`, `/register`, `/search-page`, `/products-page/{id}`, `/dashboard`, `/buyer/dashboard`, `/buyer/create-request`, `/seller/dashboard`, `/seller/add-product`, `/offers-page/{id}`, `/deals-page/{id}`, `/orders-page/{id}`, `/admin/dashboard`.

## AI Functionality

All four capabilities run locally and deterministically, so they work offline and give repeatable results.

| Capability | Where | How it works |
| --- | --- | --- |
| Requirement analysis | `app/ai/analyzer.py` | Pattern and keyword rules extract brand (explicit or inferred from product names), category, condition, budget (formats such as `250k`, `250,000`, `under 300000`), Pakistani city, and specs such as storage, RAM, and GPU. Missing budgets fall back to a default of 50,000. |
| Product matching | `app/services/matching_service.py` | Scores every active product that the buyer does not own, then keeps matches at or above a threshold of 40. |
| Negotiation advice | `app/ai/negotiation_assistant.py` | Recommends accepting when the offer is within budget and at least 8% below list price; otherwise suggests a counter around 7% lower, capped at the buyer's budget. |
| Product comparison | `app/ai/comparison_assistant.py` | Compares real database products on price, condition, warranty, and stock and writes pros, cons, and a verdict. Item ratings use a fixed baseline value rather than review data. |

**Matching weights** (overridable per call through the `/buyer-requests/{id}/match` body):

| Factor | Weight | Based on |
| --- | --- | --- |
| Relevance | 35% | Category, brand, model, and title keyword overlap |
| Price | 25% | Position relative to the buyer's maximum budget |
| Seller trust | 15% | Verification flag and inventory size (a heuristic, not review-derived) |
| Condition | 10% | Requested versus listed condition |
| Location and delivery | 10% | City match or nationwide delivery |
| Availability | 5% | Stock versus requested quantity |

**Guardrails.** `app/ai/guardrails.py` truncates input to 1,000 characters and masks common prompt-injection phrases before the analyser processes it, and provides a helper that strips fields such as `private_min_price` and password hashes from data meant for AI use.

## Authentication and Security

Implemented controls:

- bcrypt password hashing, password-strength validation, and constant-time password verification.
- JWT access tokens with issuer validation and expiry; HTTP-only, SameSite cookie.
- Role checks for admin routes and ownership or participant checks on deals, orders, payments, deliveries, reviews, and disputes.
- A seller's `private_min_price` is only returned to the product owner or an admin.
- Rate limiting by IP and account: login 5 attempts per 15 minutes per account, registration 5 per hour, password reset 3 per 15 minutes, AI endpoints 10 per minute, offers 10 per minute, general authenticated routes 60 per minute, anonymous search 60 per minute. Responses return `429` with `Retry-After`.
- Payment webhook checks an HMAC-style signature, matches the amount against the order, and uses an idempotency key to reject replays.
- Orders and payments support idempotency keys; order creation guards against overselling.
- Audit log records for registration, login, offers, deals, orders, payments, deliveries, reviews, disputes, and password events, with sensitive keys stripped from stored details.

Before any public deployment, the following development conveniences must be addressed (also listed in [docs/SECURITY.md](docs/SECURITY.md) and [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)):

- Replace the default `SECRET_KEY` and keep it out of source control.
- Restrict `CORS_ORIGINS` and set `COOKIE_SECURE=true` behind HTTPS.
- The password-reset endpoint currently returns the reset token in its response because no email delivery exists.
- The payment webhook verification is intended for development and tests; replace it with provider-grade signature verification when a real gateway is added.
- Client IP detection trusts `X-Forwarded-For`; configure it for your proxy setup.

## Testing

```bash
pytest
```

The suite uses an in-memory SQLite database, seeds categories, and rolls back each test, so it never touches `dealbridge.db`. Redis is not required; the rate limiter falls back to memory.

| Group | Folder | Covers |
| --- | --- | --- |
| Unit | `tests/unit/` | Matching scores, commission precision, order state transitions, rate-limit window |
| Integration | `tests/integration/` | Auth, products and private-price redaction, buyer requests, offers and negotiation, deals and orders, payments and delivery, reviews and disputes, page rendering |
| Security | `tests/security/` | Role checks, IDOR protection, rate limiting |
| End-to-end | `tests/e2e/` | Full marketplace workflow, inventory oversell protection |

## Deployment

Deployment packaging is **not implemented** in this repository: there is no Dockerfile, Compose file, CI/CD workflow, or process-manager configuration. The runtime entry point is `uvicorn app.main:app`. A production checklist (secrets, database, Redis, HTTPS cookies, CORS, migrations, backups, monitoring) is in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Roadmap

### Completed (verified in source)

- [x] Registration, login, logout, password change, and password-reset token flow
- [x] Product catalog with categories, images, attributes, stock, archiving, and private minimum price
- [x] Product search with filters, sorting, and pagination
- [x] Natural-language buyer requirements with rule-based extraction
- [x] Weighted, explainable product matching with configurable weights
- [x] Seller offers, counter-offers, negotiation messages, and offer history
- [x] Deal snapshots with commission calculation and commission records
- [x] Orders with idempotency, stock reservation, cancellation stock restore, and validated transitions
- [x] Payment records, idempotent webhook handling, and delivery tracking
- [x] Reviews, disputes with admin resolution, and in-app notifications
- [x] Audit logging and admin analytics, audit log, and user status endpoints
- [x] Buyer, seller, and admin dashboards
- [x] Redis-backed rate limiting with in-memory fallback
- [x] Alembic initial migration and idempotent demo seeding
- [x] Unit, integration, security, and end-to-end test suites

### Planned improvements

- [ ] External AI provider integration with configuration, fallback, and privacy controls
- [ ] Semantic or vector search and richer facets
- [ ] Email delivery for password reset and notifications
- [ ] Payment gateway checkout, verified provider webhooks, refunds, and seller payouts
- [ ] Courier integrations and live tracking
- [ ] Seller verification and reputation scoring derived from reviews
- [ ] Image upload endpoints with storage and scanning
- [ ] Refresh tokens, token revocation, MFA, CSRF protection, and security headers
- [ ] Docker packaging, CI/CD, observability, and a deployment runbook
- [ ] Pagination metadata and an expanded admin toolset

These items are sourced from [docs/ROADMAP.md](docs/ROADMAP.md) and are not part of the current implementation.

## Contributing

1. Read the related route, service, schema, model, and tests before changing behavior.
2. Keep business rules in `app/services/`, HTTP concerns in `app/api/`, and contracts in `app/schemas/`.
3. Keep money calculations in `Decimal` and preserve existing ownership and participant checks.
4. Never expose `private_min_price`, password hashes, tokens, or secrets.
5. Add or update tests in the matching group, run `pytest`, and update `docs/` and this README when visible behavior changes.

Treat payment webhook changes as security-sensitive. More detail is in [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md).

## Author

Developed and designed by **Youza Ahsan**.
