from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ServiceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=120)
    base_price: float = Field(gt=0)


class ServiceOut(ServiceCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class TreatmentCreate(BaseModel):
    appointment_id: int = Field(gt=0)
    service_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    final_price: float = Field(gt=0)


class TreatmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    appointment_id: int
    service_id: int
    quantity: int
    final_price: float
    created_at: datetime
    service_name: Optional[str] = None
    appointment_date: Optional[str] = None
    patient_name: Optional[str] = None
