from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List

class UserBase(BaseModel):
    username: str
    email: EmailStr
    role: str

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: str = "admin"  # Default role for registration

class User(UserBase):
    id: str  # MongoDB ObjectId as string
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None

class DoctorCreate(BaseModel):
    username: str
    email: EmailStr
    name: str
    specialization: str
    available_time_slots: List[str]
    # Password will be auto-generated

class Doctor(BaseModel):
    id: str  # MongoDB ObjectId as string
    name: str
    specialization: str
    available_time_slots: List[str]
    
    class Config:
        from_attributes = True

class PatientCreate(BaseModel):
    username: str
    email: EmailStr
    name: str
    age: int
    gender: str
    contact: str
    address: str
    # Password will be auto-generated

class PasswordChange(BaseModel):
    old_password: str
    new_password: str

class Patient(BaseModel):
    id: str  # MongoDB ObjectId as string
    name: str
    age: int
    gender: str
    contact: str
    address: str
    
    class Config:
        from_attributes = True

class AppointmentCreate(BaseModel):
    patient_id: str  # MongoDB ObjectId as string
    doctor_id: str  # MongoDB ObjectId as string
    appointment_date: datetime
    time_slot: str
    notes: Optional[str] = None

class Appointment(BaseModel):
    id: str  # MongoDB ObjectId as string
    patient_id: str
    doctor_id: str
    appointment_date: datetime
    time_slot: str
    status: str
    notes: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class ReportCreate(BaseModel):
    patient_id: str  # MongoDB ObjectId as string
    appointment_id: Optional[str] = None  # MongoDB ObjectId as string
    report_type: str

class Report(BaseModel):
    id: str  # MongoDB ObjectId as string
    patient_id: str
    report_type: str
    file_path: str
    file_type: str
    uploaded_at: datetime
    ai_summary: Optional[str]
    
    class Config:
        from_attributes = True

class MedicineItem(BaseModel):
    medicine_name: str
    dosage: str  # e.g., "500mg", "10ml"
    frequency: str  # e.g., "Twice daily", "Three times daily"
    duration: str  # e.g., "7 days", "2 weeks"
    instructions: Optional[str] = None  # e.g., "After meals"

class PrescriptionCreate(BaseModel):
    patient_id: str
    appointment_id: Optional[str] = None
    medicines: List[MedicineItem]
    diagnosis: Optional[str] = None
    notes: Optional[str] = None

class Prescription(BaseModel):
    id: str
    patient_id: str
    doctor_id: str
    appointment_id: Optional[str] = None
    medicines: List[MedicineItem]
    diagnosis: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
