# Buyer Guide

## 1. Create an account and sign in

Register at `/register` or `POST /auth/register`, then sign in at `/login` or `POST /auth/login`. The web flow stores an HTTP-only access-token cookie.

## 2. Discover products

Use `/search-page` for the UI or `GET /products` for the API. Search by keyword and filter by category, brand, condition, location, price range, and stock. Product details are available at `/products-page/{product_id}` or `GET /products/{product_id}`.

## 3. Create a buyer request

Open `/buyer/create-request` or submit `POST /buyer-requests`. Provide natural-language text and optional structured fields. The system stores the request, fills selected missing values with its local analyser, and calculates initial matches.

Your buyer dashboard is at `/buyer/dashboard`. Use `GET /buyer-requests?my_requests=true` to retrieve your requests through the API.

## 4. Review and negotiate offers

Sellers submit offers to your request. View an offer, counter it, send a message, or reject it through the offer routes; the UI has `/offers-page/{offer_id}`. The negotiation assistant can provide a deterministic recommendation, but it does not change an offer for you.

## 5. Accept and order

Accept an offer through `POST /offers/{offer_id}/accept`. This creates a deal snapshot. Create an order from the deal with shipping address (and optional city/contact/idempotency key) using `POST /orders`.

## 6. Payment, tracking, and post-order actions

Record payment with `POST /payments`. Follow order and delivery information through the order endpoints/UI. After delivery or completion, you can review the seller once. You can also open a dispute for an order in which you participate.

## Limitations

Email/payment confirmation, external payment checkout, courier tracking, shipping-label creation, and real-time notification delivery are not currently implemented.
