# FBS Claims Management System

A Django REST Framework backend for managing insurance claims with JWT authentication, PostgreSQL, and a workflow-based status system.

---

## Tech Stack

- **Framework**: Django 4.2 + Django REST Framework 3.14
- **Database**: PostgreSQL
- **Auth**: JWT via `djangorestframework-simplejwt`
- **Python**: 3.10+

---

## Project Structure

```
Claims-Management/
├── manage.py
├── requirements.txt
├── .env.example
├── claims_management/          # Project config
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── accounts/                   # Auth & user management
│   ├── models.py               # UserProfile with roles
│   ├── serializers.py
│   ├── views.py                # Register, Login, Logout, Profile
│   └── urls.py
└── claims/                     # Core claims domain
    ├── models.py               # Claim, ClaimDocument, ClaimStatusHistory
    ├── serializers.py
    ├── views.py
    └── urls.py
```

---

## Setup

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux/Mac

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your PostgreSQL credentials

# 4. Run migrations
python manage.py migrate

# 5. Create superuser
python manage.py createsuperuser

# 6. Start server
python manage.py runserver
```

---

## API Endpoints

### Auth (`/api/auth/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/auth/register/` | Register new user | No |
| POST | `/api/auth/login/` | Login, get tokens | No |
| POST | `/api/auth/logout/` | Blacklist refresh token | Yes |
| POST | `/api/auth/token/refresh/` | Refresh access token | No |
| GET | `/api/auth/profile/` | Current user profile | Yes |

### Claims (`/api/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/claims/` | List all claims | Yes |
| POST | `/api/claims/` | Submit a new claim | Yes |
| GET | `/api/claims/my/` | My submitted claims | Yes |
| GET | `/api/claims/<id>/` | Claim detail | Yes |
| PUT | `/api/claims/<id>/` | Update claim (PENDING only) | Yes |
| POST | `/api/claims/<id>/status/` | Update claim status | Yes |
| GET | `/api/claims/<id>/history/` | Status change history | Yes |

---

## Request / Response Examples

### Register
```json
POST /api/auth/register/
{
  "username": "adjuster01",
  "email": "adjuster@fbs.com",
  "first_name": "Ravi",
  "last_name": "Kumar",
  "password": "secure1234",
  "role": "ADJUSTER"
}
```

### Submit Claim
```json
POST /api/claims/
Authorization: Bearer <access_token>
{
  "policy_number": "POL-2024-001",
  "claimant_name": "Anitha Sharma",
  "claim_type": "HEALTH",
  "amount_claimed": "75000.00",
  "description": "Hospitalization for appendix surgery"
}
```

### Update Claim Status
```json
POST /api/claims/5/status/
Authorization: Bearer <access_token>
{
  "status": "APPROVED",
  "amount_approved": "70000.00",
  "notes": "All documents verified. Approved 70k of 75k claimed."
}
```

---

## Claim Workflow

```
PENDING → UNDER_REVIEW → APPROVED
                       → REJECTED
```

- Claims start in `PENDING` state when submitted.
- A claims adjuster moves them to `UNDER_REVIEW`.
- A manager then either `APPROVED` or `REJECTED` the claim.
- Every status change is recorded in `ClaimStatusHistory`.

---

## User Roles

| Role | Description |
|------|-------------|
| `CLAIMANT` | Submits and views their own claims |
| `ADJUSTER` | Reviews and moves claims to UNDER_REVIEW |
| `MANAGER` | Approves or rejects claims |
| `ADMIN` | Full access |

---

## Database Schema

### `claims_claim`
| Column | Type | Notes |
|--------|------|-------|
| id | bigint PK | |
| claim_number | varchar(20) | Unique, auto-generated |
| policy_number | varchar(20) | |
| claimant_name | varchar(100) | |
| claim_type | varchar(20) | HEALTH/VEHICLE/PROPERTY/LIFE |
| status | varchar(20) | PENDING/UNDER_REVIEW/APPROVED/REJECTED |
| amount_claimed | decimal(12,2) | |
| amount_approved | decimal(12,2) | Nullable |
| description | text | |
| submitted_by_id | bigint FK | → auth_user |
| created_at | timestamp | |
| updated_at | timestamp | |

### `claims_claimstatushistory`
| Column | Type | Notes |
|--------|------|-------|
| id | bigint PK | |
| claim_id | bigint FK | → claims_claim |
| old_status | varchar(20) | |
| new_status | varchar(20) | |
| changed_by_id | bigint FK | → auth_user |
| changed_at | timestamp | |
| notes | text | |
