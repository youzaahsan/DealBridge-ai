# AI Features

## Current implementation

Despite the product name, the current AI-related functionality is fully local and deterministic. No request path calls OpenAI, Gemini, or another external model provider. `AI_PROVIDER`, `AI_API_KEY`, and `AI_REQUEST_TIMEOUT` are configuration placeholders for a future provider integration.

## Requirement analysis

`POST /ai/analyze-requirement` and buyer-request creation use `app/ai/analyzer.py`.

The analyser:

- Limits/sanitizes input text.
- Recognizes a fixed list of brands, category keywords, Pakistani cities, basic condition terms, budget formats, storage/RAM/GPU features, and a small set of model patterns.
- Extracts budget values such as `250k`, `250,000`, or `under 300000`.
- Uses PKR 50,000 as a fallback maximum budget when no value can be parsed.
- Produces structured data and a nominal confidence score of `0.95`.

Unknown categories fall back to `Other`. This is a rule-based parser, not a generative language model.

## Matching engine

Buyer request creation also calculates matches against active products excluding the request creator's own listings. The default weighted score is:

| Factor | Weight |
| --- | ---: |
| Relevance | 35% |
| Price | 25% |
| Seller trust | 15% |
| Condition | 10% |
| Location/delivery | 10% |
| Availability | 5% |

The engine writes matches whose score is at least 40, returning the reason string and component scores. Custom weights can be supplied to the explicit match endpoint. Weights are not required by the schema to sum to 1, so callers should provide a sensible total.

“Seller trust” is a heuristic: baseline 85, +10 for `is_verified`, and +5 when the seller has more than two listed products. It is not a separate reputation-scoring system.

## Negotiation assistant

`POST /ai/negotiate-assistant` compares the offer with listed price and, when available, buyer budget. It recommends accepting an in-budget offer with at least 8% list-price discount; otherwise it recommends a counter at 93% of the offer, capped to budget where applicable. It does not send messages, change offers, or execute a transaction.

## Product comparison

`POST /ai/compare-products` accepts two to five IDs and returns a comparison of available product fields: price, condition, warranty, and stock. It selects a lowest-price option and may mention a new-condition alternative. The `rating` field is currently a fixed baseline `4.8`; it is not calculated from `Review` records.

## Guardrails

The prompt sanitizer truncates input to 1,000 characters and replaces a fixed set of suspicious phrases/patterns. `scrub_private_fields` removes selected keys from a dictionary, but no external AI payload is sent in the current code.

## Planned / Future Enhancement

External model provider invocation, retrieval/context sourcing, model evaluation, provider fallback, moderation service integration, model telemetry, and configurable analysis pipelines are not currently implemented.
