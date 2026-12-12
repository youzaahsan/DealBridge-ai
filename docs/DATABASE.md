# Database

## Engine and migrations

SQLAlchemy is configured in `app/database/connection.py`. The default URL is `sqlite:///./dealbridge.db`; SQLite foreign-key enforcement is enabled for each connection. Alembic has one committed initial migration in `alembic/versions/`.

The application also creates all registered tables on startup. Use migrations deliberately in managed environments; automatic `create_all()` remains part of current behavior.

## Entities

| Domain | Tables | Notes |
| --- | --- | --- |
| Accounts | `users`, `user_profiles` | One profile per user; users default to seller-capable in registration. |
| Catalog | `categories`, `products`, `product_images`, `product_attributes` | Products store public price and restricted `private_min_price`. |
| Demand | `buyer_requests`, `match_results` | Requirement source/structured data and calculated scores/reasons. |
| Negotiation | `offers`, `offer_history`, `negotiation_messages` | History and messages persist the negotiation trail. |
| Commerce | `deals`, `orders`, `order_items`, `commissions` | Deal financial snapshot; one order per deal. |
| Fulfilment | `payments`, `payment_events`, `deliveries` | One payment and one delivery per order. |
| Trust/operations | `reviews`, `disputes`, `notifications`, `audit_logs` | Reviews are unique per order/reviewer. |

## Important relationships and constraints

- A `UserProfile` has a unique `user_id`.
- A `Deal` has a unique `offer_id`; an `Order` has a unique `deal_id`.
- `Commission` has one deal and, when linked, one order.
- A `Payment` has one order. `PaymentEvent.idempotency_key` is unique.
- `Delivery.order_id` is unique.
- `Review` is unique for `(order_id, reviewer_id)` and database-constrained to ratings 1–5.
- Categories cannot be removed while products reference them; most dependent marketplace records use either `CASCADE`, `RESTRICT`, or `SET NULL` according to their model definition.

## Monetary values and currency

Money is stored as `Numeric(12, 2)` and calculated with Python `Decimal`. Deal and order records use PKR by default. Deal snapshots capture the commission rate, commission amount, gross total, and seller payout at offer acceptance, rather than deriving them later from live product data.

## Indexing

The schema indexes common lookup/filter fields, including product status/category/price (`idx_product_search`), product title/brand/model/location/condition, email, request and offer foreign keys/status, and identifier fields. The service search query uses active product status and optional filters.

## Seed data

Startup seeds 15 categories only when the categories table is empty, then invokes demo product seeding. `seed_demo.py` can be run manually and is intended to be idempotent. The particular local `dealbridge.db` is runtime data and should not be treated as an authoritative production dataset.
