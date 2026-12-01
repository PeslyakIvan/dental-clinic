from datetime import date, time

from sqlalchemy.orm import Session

from .models import Appointment


def seed_data(db: Session):
    if db.query(Appointment).first():
        return
    # assumes users-service seeded doctor_id=1, patient_id=1
    db.add(Appointment(appointment_date=date.today(), appointment_time=time(10, 0), patient_id=1, doctor_id=1, status="scheduled"))
    db.commit()
