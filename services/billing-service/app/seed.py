from sqlalchemy.orm import Session

from .models import Service, Treatment


def seed_data(db: Session):
    if not db.query(Service).first():
        services = [
            Service(name="Консультация", category="Диагностика", base_price=30.00),
            Service(name="Пломбирование", category="Терапия", base_price=120.00),
            Service(name="Удаление зуба", category="Хирургия", base_price=150.00),
        ]
        db.add_all(services)
        db.commit()
        for s in services:
            db.refresh(s)
    if not db.query(Treatment).first():
        svc = db.query(Service).first()
        if svc:
            db.add(Treatment(appointment_id=1, service_id=svc.id, quantity=1, final_price=svc.base_price))
            db.commit()
