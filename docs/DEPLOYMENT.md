# Deployment

## Current state

Dockerfiles, Docker Compose files, deployment manifests, infrastructure-as-code, CI/CD workflows, and process-manager configuration are **not currently implemented** in this repository.

The documented runtime entry point is:

```powershell
uvicorn app.main:app
```

## Production checklist

Before public deployment:

1. Supply a strong, private `SECRET_KEY`; do not use the committed development default.
2. Set `DATABASE_URL` to the intended managed database. PostgreSQL support is implied by included `psycopg-binary`, but its deployment is not configured here.
3. Configure a reachable Redis server if rate-limit state must be shared across workers/instances.
4. Set `COOKIE_SECURE=true` and serve the application behind HTTPS.
5. Replace wildcard `CORS_ORIGINS` with a restricted origin list.
6. Run Alembic migrations as part of deployment planning and reconcile that with the app's current startup `create_all()` behavior.
7. Put secrets in the deployment platform's secret store, not in source control.
8. Configure request logging, error monitoring, backups, health checks, process supervision, and TLS termination in the hosting environment.

## Database behavior

At startup the app calls `Base.metadata.create_all()` and may seed categories/demo products when empty. This is convenient for development but should be evaluated before production use, especially for managed schema changes or environments where automatic demo data is undesirable.

## Planned / Future Enhancement

Container packaging, production server worker settings, Kubernetes/App Service manifests, CI test pipeline, release automation, migrations-only startup policy, observability integration, and a deployment runbook are planned / future enhancements.
