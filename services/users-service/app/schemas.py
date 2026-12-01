from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    username: str
    doctor_id: Optional[int] = None


class LoginRequest(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    role: str
    doctor_id: Optional[int] = None
    created_at: datetime


class DoctorBase(BaseModel):
    full_name: str = Field(min_length=1, max_length=200)
    specialty: str = Field(min_length=1, max_length=120)
    phone: str = Field(min_length=1, max_length=50)
    email: str = Field(min_length=3, max_length=200)
    hire_date: Optional[date] = None


class DoctorCreate(DoctorBase):
    pass


class DoctorOut(DoctorBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    hire_date: date


class PatientBase(BaseModel):
    full_name: str = Field(min_length=1, max_length=200)
    phone: str = Field(min_length=1, max_length=50)
    email: str = Field(min_length=3, max_length=200)
    registration_date: Optional[date] = None


class PatientCreate(PatientBase):
    pass


class PatientOut(PatientBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    registration_date: date
