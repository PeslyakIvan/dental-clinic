from datetime import date

from sqlalchemy.orm import Session

from .models import Doctor, Patient, User
from .security import get_password_hash


def seed_data(db: Session):
    if not db.query(Doctor).first():
        doctors = [
            Doctor(full_name="Иванов Иван Иванович", specialty="Терапевт", phone="+375291111111", email="ivanov@clinic.local", hire_date=date(2023, 1, 10)),
            Doctor(full_name="Петрова Анна Сергеевна", specialty="Хирург", phone="+375292222222", email="petrova@clinic.local", hire_date=date(2022, 5, 15)),
        ]
        db.add_all(doctors)
        db.commit()
        for d in doctors:
            db.refresh(d)
    else:
        doctors = db.query(Doctor).order_by(Doctor.id).all()

    if not db.query(Patient).first():
        patients = [
            Patient(full_name="Сидоров Пётр", phone="+375293333333", email="sidorov@mail.local", registration_date=date.today()),
            Patient(full_name="Козлова Мария", phone="+375294444444", email="kozlova@mail.local", registration_date=date.today()),
        ]
        db.add_all(patients)
        db.commit()

    if not db.query(User).filter(User.username == "admin").first():
        db.add(User(username="admin", password_hash=get_password_hash("admin123"), role="admin"))
    doctor = doctors[0] if doctors else db.query(Doctor).first()
    if doctor and not db.query(User).filter(User.username == "doctor").first():
        db.add(User(username="doctor", password_hash=get_password_hash("doctor123"), role="doctor", doctor_id=doctor.id))
    db.commit()
