# Testing

## Run the suite

```powershell
pytest
```

The tests use pytest, FastAPI `TestClient`, and an in-memory SQLite database. The test setup creates the ORM schema, enables SQLite foreign keys, seeds categories, and rolls back the per-test transaction.

## Coverage present in the repository

| Group | Verified areas |
| --- | --- |
| Unit | Matching factor scoring, commission precision, allowed order transitions, sliding-window behavior. |
| Integration | Registration/login, category/product behavior and private-price redaction, buyer request/matching, offers/negotiation, deal/order lifecycle, payment/delivery, review/dispute, page rendering/OpenAPI. |
| Security | Missing/forged credentials, admin role checks, login/AI rate limits, product and deal IDOR protections. |
| End-to-end | Complete marketplace workflow and inventory oversell protection. |

## Test data

Fixtures provide buyer, seller, and admin accounts plus signed JWT headers. Categories are seeded into the in-memory test database. The production/local `dealbridge.db` is not used by this test setup.

## Notes

- Tests use the `mock-valid-sig` value for the payment webhook scenario.
- The rate limiter may use its process-memory fallback during local tests if Redis is unavailable.
- No coverage-report configuration is committed; `pytest-cov` is not listed in `requirements.txt`.
