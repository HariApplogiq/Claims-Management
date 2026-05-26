# FBS Backend Interview Repo

A small FastAPI + SQLAlchemy claims-management service (auth + claims workflow).
It **runs**, but it has several defects hidden in otherwise-working code.

## Setup

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs

## Flow
1. `POST /register` → create a user
2. `POST /login` → get a JWT (`access_token`)
3. Authorize in `/docs` with the token
4. `POST /claims`, `GET /claims`, `PATCH /claims/{id}/status`, `GET /reports/approved-total`

## Your tasks

1. **Explain the request flow:** Router → Service → DB → Response. Walk through one endpoint.
2. **Find and fix the bugs.** There are several. Some are obvious, some are subtle.
   Look for problems in: pagination, the duplicate-claim rule, the status workflow,
   JWT handling, money/amount handling, query performance, and DB session management.
3. **Explain the JWT flow** and identify what's wrong with the current implementation.
4. **Optimize** the claims-listing and the approved-total report for a table with 100M rows.

## Bonus
- Add DB-level constraints to enforce the rules you fixed in code.
- Add proper error handling / transaction rollback.
