# API Reference

## Base paths and authentication

Every JSON router is exposed twice:

- Directly, such as `POST /auth/login`.
- Under the mounted API, such as `POST /api/v1/auth/login`.

The generated schemas are available at `/docs`, `/openapi.json`, `/api/v1/docs`, and `/api/v1/openapi.json`. Send authenticated requests using `Authorization: Bearer <access_token>` or the `dealbridge_access_token` login cookie.

Unless otherwise noted, validation failures return `422`, domain errors return their stated HTTP status, and rate-limit failures return `429` with `Retry-After` and `retry_after`.

## Authentication and users

| Method | Path | Access | Description |
| --- | --- | --- | --- |
| POST | `/auth/register` | Public | Register a user and profile. |
| POST | `/auth/login` | Public | Returns JWT/user data and sets the access-token cookie. |
| POST | `/auth/logout` | Public | Deletes the access-token cookie. |
| POST | `/auth/forgot-password` | Public | Requests reset token; current MVP response includes it when the account exists. |
| POST | `/auth/reset-password` | Public | Resets password with a valid 15-minute reset token. |
| GET | `/users/me` | Authenticated | Return the current user. |
| PATCH | `/users/me` | Authenticated | Update profile fields. |
| POST | `/users/me/change-password` | Authenticated | Change password using old and new values. |

Registration requires `email`, `password`, and `full_name`. Passwords must contain at least eight characters, uppercase and lowercase letters, and a number or special character.

## Products and categories

| Method | Path | Access | Description |
| --- | --- | --- | --- |
| GET | `/categories` | Public | List active categories. |
| GET | `/products` | Public | Search active products. |
| POST | `/products` | Seller | Create a product. |
| GET | `/products/{product_id}` | Public | View a product; owner/admin receives private minimum price. |
| PATCH | `/products/{product_id}` | Owner or admin | Update a product. |
| DELETE | `/products/{product_id}` | Owner or admin | Archive product; it is not deleted. |

`GET /products` supports `q`, `category_id`, `brand`, `condition`, `location`, `min_price`, `max_price`, `in_stock_only`, `sort_by` (`newest`, `price_asc`, `price_desc`), `page`, and `page_size` (1–100). It returns a list rather than a pagination envelope.

`private_min_price` is accepted for product creation/update but is omitted from the public response model.

## Buyer requests and matching

| Method | Path | Access | Description |
| --- | --- | --- | --- |
| POST | `/buyer-requests` | Authenticated | Create a request, analyse it, and calculate initial matches. |
| GET | `/buyer-requests` | Authenticated | List requests; supports `my_requests`, `status`, `category_id`, `page`, and `page_size`. |
| GET | `/buyer-requests/{request_id}` | Public | Return a request. |
| POST | `/buyer-requests/{request_id}/match` | Authenticated | Recalculate matches; optional body supplies matching weights. |

The creation body requires `original_request`; optional fields include title, category, brand, model, condition, budget, location, quantity, and preferences. If key fields are absent, the local analyser supplies values or a fallback maximum budget of PKR 50,000.

## Offers, deals, and orders

| Method | Path | Access | Description |
| --- | --- | --- | --- |
| POST | `/offers` | Seller | Submit offer for another buyer's open/matched/negotiating request. |
| GET | `/offers/{offer_id}` | Authenticated | View offer, history, and negotiation messages. |
| POST | `/offers/{offer_id}/counter` | Participant or admin | Counter an offer. |
| POST | `/offers/{offer_id}/message` | Participant or admin | Add negotiation message. |
| POST | `/offers/{offer_id}/reject` | Participant or admin | Reject an offer. |
| POST | `/offers/{offer_id}/accept` | Authenticated buyer service check | Accept offer and create deal snapshot. |
| GET | `/deals` | Authenticated | List the caller's buyer/seller deals. |
| GET | `/deals/{deal_id}` | Participant or admin | View a deal. |
| POST | `/orders` | Deal buyer or admin | Create/retrieve idempotent order for a deal. |
| GET | `/orders` | Authenticated | List caller's buyer/seller orders. |
| GET | `/orders/{order_id}` | Participant or admin | View an order. |
| PATCH | `/orders/{order_id}/status` | Participant or admin | Apply a permitted status transition. |

Accepting an offer requires the buyer account associated with it. A deal snapshots the agreed product title/SKU, amount, commission, and payout. An order decrements stock and creates its order item and delivery record. `idempotency_key` is supported for orders.

## Payments, delivery, reviews, and disputes

| Method | Path | Access | Description |
| --- | --- | --- | --- |
| POST | `/payments` | Buyer or admin | Record one payment for an order. |
| POST | `/payments/webhook` | Signature validated | Process an online-payment event. |
| PATCH | `/delivery/{delivery_id}` | Seller or admin | Update tracking, courier, fees, estimate, or delivery status. |
| POST | `/reviews` | Order participant | Review counterpart after delivery/completion. |
| POST | `/disputes` | Order participant/admin | Open dispute for an order. |
| PATCH | `/disputes/{dispute_id}/resolve` | Admin | Resolve or dismiss a dispute. |

Payment records support `cod`, `bank_transfer`, and `online` values. The webhook verifies amount and a signature/idempotency key before marking payment complete and order confirmed. The webhook protocol is an application-local HMAC contract, not a documented integration with a named payment provider.

## Notifications, AI, and administration

| Method | Path | Access | Description |
| --- | --- | --- | --- |
| GET | `/notifications` | Authenticated | List up to 50 current-user notifications. |
| PATCH | `/notifications/{notification_id}/read` | Authenticated | Mark caller-owned notification read. |
| POST | `/notifications/read-all` | Authenticated | Mark all caller notifications read. |
| POST | `/ai/analyze-requirement` | Authenticated | Analyse natural-language requirement. |
| POST | `/ai/negotiate-assistant` | Authenticated | Produce deterministic advice for offer. |
| POST | `/ai/compare-products` | Authenticated | Compare 2–5 product IDs. |
| GET | `/admin/analytics` | Admin | Return marketplace counts and financial aggregates. |
| GET | `/admin/audit-logs` | Admin | Return recent audit logs; `limit` is 1–200. |
| GET | `/admin/users` | Admin | List users; supports `page` and `page_size`. |
| PATCH | `/admin/users/{user_id}/status` | Admin | Set the `is_active` query parameter. |

## HTML pages

The root application also renders `/`, `/login`, `/register`, `/search-page`, product pages, buyer and seller dashboards, request creation, negotiation, deal/order detail, and `/admin/dashboard`. These are server-rendered page routes, not JSON API endpoints. See [Marketplace](MARKETPLACE.md).
