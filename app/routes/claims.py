from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.db.database import get_db
from app.core.security import get_current_user
from app.services import claim_service

router = APIRouter()


class CreateClaimRequest(BaseModel):
    patient_name: str
    amount: float


class UpdateStatusRequest(BaseModel):
    status: str


@router.post("/claims")
def create_claim(
    data: CreateClaimRequest,
    db=Depends(get_db),
    username: str = Depends(get_current_user),
):
    try:
        claim = claim_service.create_claim(db, username, data.patient_name, data.amount)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"id": claim.id, "status": claim.status}


@router.get("/claims")
def list_claims(
    page: int = 1,
    page_size: int = 20,
    db=Depends(get_db),
    username: str = Depends(get_current_user),
):
    claims = claim_service.list_claims(db, page, page_size)
    return [
        {
            "id": c.id,
            "patient_name": c.patient_name,
            "amount": c.amount,
            "status": c.status,
            "owner": c.owner.username,
        }
        for c in claims
    ]


@router.patch("/claims/{claim_id}/status")
def update_status(
    claim_id: int,
    data: UpdateStatusRequest,
    db=Depends(get_db),
    username: str = Depends(get_current_user),
):
    try:
        claim = claim_service.update_status(db, claim_id, data.status)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"id": claim.id, "status": claim.status}


@router.get("/reports/approved-total")
def approved_total(db=Depends(get_db), username: str = Depends(get_current_user)):
    return {"total_approved": claim_service.total_approved_amount(db)}
