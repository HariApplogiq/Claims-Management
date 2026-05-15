from fastapi import APIRouter,Depends
from app.db.database import get_db
from app.models.claim import Claim
router=APIRouter()
@router.post('/claims')
def create_claim(data:dict,db=Depends(get_db)):
 c=Claim(patient_name=data['patient_name'],amount=data['amount'],status='Pending')
 db.add(c); db.commit(); return c
@router.get('/claims')
def list_claims(db=Depends(get_db)):
 return db.query(Claim).all() # BUG: no pagination
