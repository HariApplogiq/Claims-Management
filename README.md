# FBS Backend Interview Repo

A small FastAPI + SQLAlchemy claims-management service for an insurance claims
workflow.

The application starts and the main API flow is available, but it has defects
that a backend engineer should be able to discover, explain, and fix.

## Setup

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs

## Flow
1. `POST /register` -> create a user
2. `POST /login` -> get a JWT (`access_token`)
3. Authorize in `/docs` with the token
4. `POST /claims`, `GET /claims`, `PATCH /claims/{id}/status`, `GET /reports/approved-total`

## Your tasks

1. **Explain the request flow:** Router -> Service -> DB -> Response. Walk through one endpoint.
2. **Review the implementation:** identify correctness, security, data-modeling,
   performance, and reliability issues.
3. **Fix the issues you find:** keep the changes focused and be ready to explain
   each fix.
4. **Discuss production readiness:** explain how you would make the service work
   reliably for large claim volumes.

## Bonus
- Add tests for the behavior you changed.
- Add DB-level constraints for important business rules.
- Improve error handling and transaction safety.
