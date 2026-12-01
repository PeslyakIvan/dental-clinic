from datetime import date, datetime, time
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class AppointmentCreate(BaseModel):
    appointment_date: date
    appointment_time: time
    patient_id: int = Field(gt=0)
    doctor_id: int = Field(gt=0)


class AppointmentStatusUpdate(BaseModel):
    status: str = Field(pattern="^(scheduled|completed|cancelled)$")


class AppointmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    appointment_date: date
    appointment_time: time
    patient_id: int
    doctor_id: int
    status: str
    created_at: datetime
    patient_name: Optional[str] = None
    doctor_name: Optional[str] = None
