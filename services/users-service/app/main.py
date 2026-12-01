import time

from fastapi import FastAPI
from sqlalchemy.exc import OperationalError

from .db import Base, SessionLocal, engine
from .routers import auth, doctors, patients
from .seed import seed_data

app = FastAPI(title="Users Service", version="1.0.0")
app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(doctors.router)


@app.on_event("startup")
def on_startup():
    # Create tables and seed demo data; SQLite file is local per service.
    for _ in range(30):
        try:
            Base.metadata.create_all(bind=engine)
            break
        except OperationalError:
            time.sleep(1)
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()


@app.get("/health")
def health():
    return {"status": "ok", "service": "users-service"}
