# Contributing

## Scope

Keep contributions aligned with the existing layering:

- HTTP endpoint behavior in `app/api/`.
- Request/response schemas in `app/schemas/`.
- Business and transaction logic in `app/services/`.
- Persistence entities in `app/database/models/`.
- Cross-cutting policy in `app/core/`.

Avoid placing business rules only in templates or route handlers. Preserve `Decimal` calculations for money and existing authorization/ownership checks for marketplace resources.

## Suggested contribution flow

1. Review the related route, service, schema, model, and tests.
2. Make the smallest coherent change.
3. Add or update tests in the appropriate unit, integration, security, or end-to-end group.
4. Run `pytest`.
5. Update the relevant document in `docs/` and `README.md` when externally visible behavior changes.

## Documentation standards

Documentation must reflect the checked-in implementation. Do not describe external providers, delivery services, background jobs, or UI actions as implemented unless source code verifies them. Use **Not currently implemented** or **Planned / Future Enhancement** for gaps.

## Security expectations

- Do not expose `private_min_price`, password hashes, tokens, or configured secrets.
- Retain resource ownership and participant checks.
- Treat payment webhook changes as security-sensitive: maintain signature, amount, and idempotency validation.
- Add security tests for authorization, privacy, or limit changes.

## Developer credit

DealBridge AI was developed and designed by Youza Ahsan.
