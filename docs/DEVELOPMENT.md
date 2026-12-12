# Development

## Local workflow

1. Create and activate a virtual environment.
2. Install `requirements.txt`.
3. Set safe local configuration in `.env` if needed.
4. Run `uvicorn app.main:app --reload`.
5. Use `/docs` or `/api/v1/docs` to inspect the generated OpenAPI schema.

## Implementation conventions

- Define request and response shapes in `app/schemas/`.
- Keep route modules focused on HTTP concerns, dependency injection, and response models.
- Put state transitions and persistence rules in `app/services/`.
- Use `Decimal` for monetary calculations.
- Use the existing domain exceptions in `app/core/exceptions.py` for expected errors.
- Call `log_audit_event` for material marketplace/account mutations; create in-app notifications when a counterpart needs to be informed.

## Running tests

```powershell
pytest
```

Tests use an in-memory SQLite database with foreign keys enabled. The test client overrides the normal database dependency and seeds categories. See [Testing](TESTING.md).

## Developer utilities

```powershell
python seed_demo.py
alembic upgrade head
```

## Not currently implemented

The repository has no formatter, linter, type-checker configuration, pre-commit hook, CI pipeline, Docker workflow, or task runner. Use the commands above directly until such tooling is added.
