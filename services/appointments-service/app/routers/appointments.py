from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..clients.users_client import get_doctor, get_patient
from ..db import get_db
from ..models import Appointment
from ..schemas import AppointmentCreate, AppointmentOut, AppointmentStatusUpdate
from ..security import get_current_claims, oauth2_scheme, require_roles

router = APIRouter(prefix="/appointments", tags=["appointments"])


def _enrich(appt: Appointment, doctor_name=None, patient_name=None):
    data = AppointmentOut.model_validate(appt).model_dump()
    data["doctor_name"] = doctor_name
    data["patient_name"] = patient_name
    return data


@router.get("", response_model=list[AppointmentOut])
async def list_appointments(
    db: Session = Depends(get_db),
    claims: dict = Depends(get_current_claims),
    token: str = Depends(oauth2_scheme),
):
    q = db.query(Appointment)
    if claims.get("role") == "doctor" and claims.get("doctor_id"):
        q = q.filter(Appointment.doctor_id == claims["doctor_id"])
    appts = q.order_by(Appointment.appointment_date.desc(), Appointment.appointment_time.desc()).all()
    # best-effort enrichment; don't fail list if users service hiccups
    cache = {"doctor": {}, "patient": {}}
    result = []
    for a in appts:
        dn = pn = None
        try:
            if a.doctor_id not in cache["doctor"]:
                cache["doctor"][a.doctor_id] = (await get_doctor(a.doctor_id, token)).get("full_name")
            if a.patient_id not in cache["patient"]:
                cache["patient"][a.patient_id] = (await get_patient(a.patient_id, token)).get("full_name")
            dn, pn = cache["doctor"][a.doctor_id], cache["patient"][a.patient_id]
        except HTTPException:
            pass
        result.append(_enrich(a, dn, pn))
    return result


@router.get("/{appointment_id}", response_model=AppointmentOut)
def get_appointment(appointment_id: int, db: Session = Depends(get_db), _: dict = Depends(get_current_claims)):
    appt = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return appt


@router.post("", response_model=AppointmentOut, status_code=201)
async def create_appointment(
    payload: AppointmentCreate,
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("admin", "doctor")),
    token: str = Depends(oauth2_scheme),
):
    # cross-service existence checks
    await get_doctor(payload.doctor_id, token)
    await get_patient(payload.patient_id, token)

    appt = Appointment(
        appointment_date=payload.appointment_date,
        appointment_time=payload.appointment_time,
        patient_id=payload.patient_id,
        doctor_id=payload.doctor_id,
        status="scheduled",
    )
    db.add(appt)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Слот уже занят для этого врача")
    db.refresh(appt)
    return appt


@router.patch("/{appointment_id}/status", response_model=AppointmentOut)
def update_status(
    appointment_id: int,
    payload: AppointmentStatusUpdate,
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("admin", "doctor")),
):
    appt = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")
    appt.status = payload.status
    db.commit()
    db.refresh(appt)
    return appt


@router.delete("/{appointment_id}", status_code=204)
def delete_appointment(appointment_id: int, db: Session = Depends(get_db), _: dict = Depends(require_roles("admin"))):
    appt = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")
    db.delete(appt)
    db.commit()
