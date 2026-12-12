# Security

## Implemented controls

- Passwords use bcrypt hashing; user registration, change, and reset enforce strength rules.
- JWTs are signed with configured HS256 secret, expiry, and issuer validation.
- Authentication can use a Bearer token or HTTP-only cookie.
- Admin, seller, participant, and resource-owner checks protect sensitive operations.
- Public product responses omit `private_min_price`; owner/admin product responses may include it.
- Product, deal, and order services enforce ownership/participant access to reduce insecure direct object reference exposure.
- Rate limiting covers login, registration, password reset, AI calls, offers, general user endpoints, and anonymous product search.
- Rate-limit identities are lowercased and SHA-256 hashed before use in storage keys.
- Payment webhooks validate a configured HMAC-style signature, amount, and idempotency key.
- AI prompt input is length-limited and filters defined injection-like expressions; helper `scrub_private_fields` removes selected secret fields from dictionaries.
- Audit logging strips named sensitive fields (`password`, `token`, `secret`, `cvv`, `key`) from recorded detail dictionaries.
- SQLite foreign-key enforcement and service-level state/stock validations protect several data-integrity paths.

## Production requirements

The committed settings must be replaced before deployment:

- Set a new, high-entropy `SECRET_KEY`; the repository has a development default.
- Set `COOKIE_SECURE=true` behind HTTPS.
- Replace wildcard `CORS_ORIGINS` with explicitly allowed origins.
- Put database credentials and Redis URL in protected environment configuration.
- Use an externally reachable, resilient Redis instance if shared rate-limit state is required across processes.
- Review reverse-proxy handling before trusting `X-Forwarded-For` or `X-Real-IP`; the application currently accepts them directly.

## Not currently implemented

- CSRF token protection for cookie-authenticated browser requests.
- Refresh tokens, token revocation, session/device management, MFA, and email verification workflow.
- A real password-reset email delivery service.
- Upload endpoints or server-side file scanning, despite upload-related settings.
- A named third-party payment provider integration and its provider-specific signature contract.
- HTTPS/TLS termination, secret-management deployment manifests, security headers, CSP, or automated dependency/security scanning.

These omissions do not negate the controls above; they define the production hardening work that remains.
