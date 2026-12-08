# Security and deployment checklist

This archive is an MVP starter, not a production-ready financial service.

- Replace development bootstrap/user-ID endpoints with university SSO or verified registration.
- Add JWT access tokens, rotating refresh tokens, revocation and device/session management.
- Protect all admin, moderation, book-creation and approval routes with role-based authorization.
- Keep coin amounts server-calculated; never accept client-submitted balances.
- Preserve the unique `idempotency_key` on the coin ledger and use database transactions.
- Add rate limits, audit logs, backups, HTTPS, secret management and monitoring.
- Run semantic duplicate checks and human moderation; simple string checks are not sufficient.
- Define a funded reward pool and formal payout policy before enabling cash redemption.
