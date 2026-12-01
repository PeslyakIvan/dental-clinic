from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..clients.appointments_client import get_appointment
from ..db import get_db
from ..models import Service, Treatment
from ..schemas import TreatmentCreate, TreatmentOut
from ..security import get_current_claims, oauth2_scheme, require_roles

router = APIRouter(prefix="/treatments", tags=["treatments"])


@router.get("", response_model=list[TreatmentOut])
def list_treatments(db: Session = Depends(get_db), _: dict = Depends(get_current_claims)):
    treatments = db.query(Treatment).order_by(Treatment.id.desc()).all()
    result = []
    for t in treatments:
        item = TreatmentOut.model_validate(t).model_dump()
        item["service_name"] = t.service.name if t.service else None
        result.append(item)
    return result


@router.post("", response_model=TreatmentOut, status_code=201)
async def create_treatment(
    payload: TreatmentCreate,
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("admin", "doctor")),
    token: str = Depends(oauth2_scheme),
):
    await get_appointment(payload.appointment_id, token)
    svc = db.query(Service).filter(Service.id == payload.service_id).first()
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found")
    t = Treatment(**payload.model_dump())
    db.add(t)
    db.commit()
    db.refresh(t)
    item = TreatmentOut.model_validate(t).model_dump()
    item["service_name"] = svc.name
    return item


@router.delete("/{treatment_id}", status_code=204)
def delete_treatment(treatment_id: int, db: Session = Depends(get_db), _: dict = Depends(require_roles("admin"))):
    t = db.query(Treatment).filter(Treatment.id == treatment_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="Treatment not found")
    db.delete(t)
    db.commit()
