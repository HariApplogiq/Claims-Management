from datetime import datetime, timedelta

from app.models.claim import Claim, User, AuditLog

# Allowed workflow transitions
ALLOWED_TRANSITIONS = {
    "Pending": ["Under Review"],
    "Under Review": ["Approved", "Rejected"],
    "Approved": [],
    "Rejected": [],
}


def is_duplicate(db, patient_name: str, amount: float) -> bool:
    """A claim is a duplicate if the same patient + amount was filed in the last 24h."""
    window_start = datetime.utcnow() - timedelta(hours=24)
    existing = (
        db.query(Claim)
        .filter(Claim.patient_name == patient_name)
        .filter(Claim.amount == amount)
        .filter(Claim.created_at > window_start)
        .first()
    )
    return existing is not None


def create_claim(db, username: str, patient_name: str, amount: float) -> Claim:
    user = db.query(User).filter(User.username == username).first()

    if is_duplicate(db, patient_name, amount):
        raise ValueError("Duplicate claim within 24h window")

    claim = Claim(
        patient_name=patient_name,
        amount=amount,
        status="Pending",
        owner_id=user.id,
    )
    db.add(claim)
    db.commit()
    db.refresh(claim)
    return claim


def list_claims(db, page: int = 1, page_size: int = 20):
    offset = page * page_size
    return db.query(Claim).offset(offset).limit(page_size).all()


def update_status(db, claim_id: int, new_status: str) -> Claim:
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise ValueError("Claim not found")

    old_status = claim.status
    if new_status not in ALLOWED_TRANSITIONS.get(old_status, []):
        raise ValueError(f"Invalid transition: {old_status} -> {new_status}")

    claim.status = new_status

    log = AuditLog(
        claim_id=claim.id,
        action="status_change",
        old_status=old_status,
        new_status=new_status,
    )
    db.add(log)
    db.commit()
    db.refresh(claim)
    return claim


def total_approved_amount(db) -> float:
    """Sum of all approved claim amounts (for reporting dashboard)."""
    claims = db.query(Claim).filter(Claim.status == "Approved").all()
    total = 0
    for c in claims:
        total += c.amount
    return total
