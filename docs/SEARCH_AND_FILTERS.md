# Search and Filters

## Product API

`GET /products` searches only products whose status is `active`, and by default only those with stock greater than zero. Parameters are:

| Parameter | Behavior |
| --- | --- |
| `q` | Case-insensitive partial search across title, description, brand, and model. |
| `category_id` | Exact category ID. |
| `brand` | Case-insensitive partial brand match. |
| `condition` | Exact normalized condition match. |
| `location` | Case-insensitive partial location match. |
| `min_price` / `max_price` | Inclusive public price bounds. |
| `in_stock_only` | Defaults to `true`; set false to include zero-stock active products. |
| `sort_by` | `newest` (default), `price_asc`, or `price_desc`. |
| `page` | One-based, minimum 1. |
| `page_size` | 1–100; default 20. |

The endpoint returns a list of products. Although the service calculates total count, the API does not return it in its current response shape.

## Web search page

`/search-page` accepts only `q` and `category_id` in its route signature, calls the same service, and renders up to 24 product results. It does pass the calculated total to the template.

## Buyer-request lists

`GET /buyer-requests` supports `my_requests`, `status`, `category_id`, `page`, and `page_size`. `my_requests=true` filters to the caller; without it the route does not limit the list to the caller.

## Matching, not semantic search

Buyer-request matching is a separate deterministic ranking workflow. It examines category, brand/model/title words, price against budget, seller heuristic, condition, location/delivery text, and stock. It is not vector search, full-text search infrastructure, or an external AI retrieval system.

## Rate limit

Product search is limited by client IP using the anonymous-search policy (60 requests/minute by default). See [Rate Limiting](RATE_LIMITING.md).
