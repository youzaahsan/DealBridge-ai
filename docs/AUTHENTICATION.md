# Authentication

## Account creation and login

`POST /auth/register` validates an email and strong password, bcrypt-hashes the password with 12 rounds, creates an active/verified user and profile, and writes an audit event. Registered users are marked `is_seller=True`, allowing the same account to act as buyer and seller.

`POST /auth/login` verifies bcrypt credentials, rejects inactive accounts, returns an HS256 JWT, and sets an HTTP-only cookie. The default token lifetime is 1,440 minutes (one day).

## Token use

Authentication dependencies accept either:

```http
Authorization: Bearer <access_token>
```

or the configured `dealbridge_access_token` cookie. Tokens contain subject user ID, email, admin/seller flags, expiration, issued-at time, and issuer `dealbridge-ai`.

## Authorization

| Check | Used for |
| --- | --- |
| Authenticated user | Protected marketplace, user, AI, notification, and order operations |
| Seller | Product creation and offer submission |
| Admin | Analytics, audits, user activation, and dispute resolution |
| Ownership/participation | Product edits, offers, deals, orders, delivery, reviews, and disputes |

Service logic provides additional resource-specific checks. For example, product updates require the seller owner or admin; order reads require buyer, seller, or admin.

## Password reset

Password-reset tokens are JWTs with type `password_reset` and a 15-minute lifetime. The request endpoint returns a generic message for unknown emails to limit account enumeration. In the current MVP route, a real token is included in the JSON response for a known account; email delivery is **not currently implemented**.

## Cookie considerations

The default configuration is suitable for local development: `COOKIE_SECURE=false` and `COOKIE_SAMESITE=lax`. Set `COOKIE_SECURE=true`, configure restrictive CORS origins, and use a strong secret for HTTPS production deployments.
