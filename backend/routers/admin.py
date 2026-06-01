from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from typing import List
from datetime import datetime
import shutil
from pathlib import Path
from bson import ObjectId

import schemas, auth
from database import (
    users_collection, doctors_collection, patients_collection,
    appointments_collection, reports_collection
)
from utils import generate_temp_password
from email_service import send_credentials_email

router = APIRouter(prefix="/admin", tags=["Admin"])

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@router.post("/doctors", response_model=schemas.Doctor)
async def create_doctor(
    doctor: schemas.DoctorCreate,
    current_user: dict = Depends(auth.require_role(["admin"]))
):
    # Check if username or email exists
    existing = await users_collection.find_one({
        "$or": [{"username": doctor.username}, {"email": doctor.email}]
    })
    if existing:
        raise HTTPException(status_code=400, detail="Username or email already exists")
    
    # Generate temporary password
    temp_password = generate_temp_password()
    
    # Create user account
    user_data = {
        "username": doctor.username,
        "email": doctor.email,
        "hashed_password": auth.get_password_hash(temp_password),
        "role": "doctor"
    }
    user_result = await users_collection.insert_one(user_data)
    
    # Create doctor profile
    doctor_data = {
        "user_id": str(user_result.inserted_id),
        "name": doctor.name,
        "specialization": doctor.specialization,
        "available_time_slots": doctor.available_time_slots
    }
    doctor_result = await doctors_collection.insert_one(doctor_data)
    
    # Send credentials email
    email_sent = await send_credentials_email(
        to_email=doctor.email,
        name=doctor.name,
        username=doctor.username,
        password=temp_password,
        role="doctor"
    )
    
    created_doctor = await doctors_collection.find_one({"_id": doctor_result.inserted_id})
    created_doctor["id"] = str(created_doctor.pop("_id"))
    
    if not email_sent:
        print(f"\n{'='*60}")
        print(f"⚠️  EMAIL NOT SENT - Manual Credentials Required")
        print(f"{'='*60}")
        print(f"Doctor: {doctor.name}")
        print(f"Email: {doctor.email}")
        print(f"Username: {doctor.username}")
        print(f"Temporary Password: {temp_password}")
        print(f"{'='*60}\n")
    
    return created_doctor

@router.post("/patients", response_model=schemas.Patient)
async def create_patient(
    patient: schemas.PatientCreate,
    current_user: dict = Depends(auth.require_role(["admin"]))
):
    existing = await users_collection.find_one({
        "$or": [{"username": patient.username}, {"email": patient.email}]
    })
    if existing:
        raise HTTPException(status_code=400, detail="Username or email already exists")
    
    # Generate temporary password
    temp_password = generate_temp_password()
    
    user_data = {
        "username": patient.username,
        "email": patient.email,
        "hashed_password": auth.get_password_hash(temp_password),
        "role": "patient"
    }
    user_result = await users_collection.insert_one(user_data)
    
    patient_data = {
        "user_id": str(user_result.inserted_id),
        "name": patient.name,
        "age": patient.age,
        "gender": patient.gender,
        "contact": patient.contact,
        "address": patient.address
    }
    patient_result = await patients_collection.insert_one(patient_data)
    
    # Send credentials email
    email_sent = await send_credentials_email(
        to_email=patient.email,
        name=patient.name,
        username=patient.username,
        password=temp_password,
        role="patient"
    )
    
    created_patient = await patients_collection.find_one({"_id": patient_result.inserted_id})
    created_patient["id"] = str(created_patient.pop("_id"))
    
    if not email_sent:
        print(f"\n{'='*60}")
        print(f"⚠️  EMAIL NOT SENT - Manual Credentials Required")
        print(f"{'='*60}")
        print(f"Patient: {patient.name}")
        print(f"Email: {patient.email}")
        print(f"Username: {patient.username}")
        print(f"Temporary Password: {temp_password}")
        print(f"{'='*60}\n")
    
    return created_patient

@router.post("/appointments", response_model=schemas.Appointment)
async def create_appointment(
    appointment: schemas.AppointmentCreate,
    current_user: dict = Depends(auth.require_role(["admin"]))
):
    from datetime import datetime
    
    appointment_data = appointment.dict()
    appointment_data["patient_id"] = str(appointment_data["patient_id"])
    appointment_data["doctor_id"] = str(appointment_data["doctor_id"])
    appointment_data["status"] = "scheduled"
    appointment_data["created_at"] = datetime.utcnow()  # Add created_at field
    
    result = await appointments_collection.insert_one(appointment_data)
    created_appointment = await appointments_collection.find_one({"_id": result.inserted_id})
    created_appointment["id"] = str(created_appointment.pop("_id"))
    return created_appointment

@router.post("/reports/upload")
async def upload_report(
    patient_id: str,
    report_type: str,
    file: UploadFile = File(...),
    appointment_id: str = None,
    current_user: dict = Depends(auth.require_role(["admin"]))
):
    file_ext = file.filename.split(".")[-1].lower()
    file_path = UPLOAD_DIR / f"patient_{patient_id}_{file.filename}"
    
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    report_data = {
        "patient_id": patient_id,
        "appointment_id": appointment_id,
        "report_type": report_type,
        "file_path": str(file_path),
        "file_type": file_ext,
        "uploaded_at": datetime.utcnow()
    }
    result = await reports_collection.insert_one(report_data)
    
    return {"message": "Report uploaded successfully", "report_id": str(result.inserted_id)}

@router.get("/reports/{report_id}/view")
async def view_report(
    report_id: str,
    current_user: dict = Depends(auth.require_role(["admin", "doctor"]))
):
    """Get report file for viewing"""
    try:
        report = await reports_collection.find_one({"_id": ObjectId(report_id)})
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        from fastapi.responses import FileResponse
        file_path = Path(report["file_path"])
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Report file not found")
        
        return FileResponse(
            path=str(file_path),
            media_type=f"application/{report['file_type']}",
            filename=file_path.name
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/patients")
async def list_patients(
    current_user: dict = Depends(auth.require_role(["admin"]))
):
    patients = []
    async for patient in patients_collection.find():
        patient["id"] = str(patient.pop("_id"))
        patients.append(patient)
    return patients

@router.get("/doctors")
async def list_doctors(
    current_user: dict = Depends(auth.require_role(["admin"]))
):
    doctors = []
    async for doctor in doctors_collection.find():
        doctor["id"] = str(doctor.pop("_id"))
        doctors.append(doctor)
    return doctors

@router.get("/appointments/patient/{patient_id}")
async def get_patient_appointments(
    patient_id: str,
    current_user: dict = Depends(auth.require_role(["admin"]))
):
    """Get all appointments for a specific patient"""
    appointments = []
    async for apt in appointments_collection.find({"patient_id": patient_id}).sort("appointment_date", -1):
        apt["id"] = str(apt.pop("_id"))
        appointments.append(apt)
    return appointments
