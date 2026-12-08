# API overview

## Core workflow
1. Create/import a student with `POST /dev/bootstrap-user` (development only).
2. Add a book with `POST /books`.
3. Start a reading with `POST /readings`.
4. Submit a review (`POST /readings/{id}/review`) of at least 100 characters.
5. Submit 5 or more questions (`POST /readings/{id}/questions`).
6. A moderator approves via `POST /readings/{id}/approve`.
7. Coin is issued server-side once using the unique key `book-complete:{reading_id}`.
8. Check balance with `GET /me/coins?user_id=1`.
9. Submit a reward request with `POST /rewards`.

## Security checklist before launch
- Replace development bootstrap with verified university identity / SSO.
- Require authentication and authorization on every user-specific endpoint.
- Protect book creation and approval endpoints with moderator/admin role checks.
- Do not accept `user_id` from an untrusted client once authentication exists; derive it from the authenticated principal.
- Add Alembic migrations, tests, rate limiting, logging, monitoring, backups, and privacy policy.
- Review reward accounting, payout eligibility, fraud, and local legal/tax requirements.
