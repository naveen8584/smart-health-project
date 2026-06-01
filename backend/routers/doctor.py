from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from datetime import datetime
import auth
import schemas
from database import patients_collection, appointments_collection, reports_collection, prescriptions_collection, doctors_collection
from gemini_service import analyze_patient_history

router = APIRouter(prefix="/doctor", tags=["Doctor"])

@router.get("/patients")
async def list_patients(
    current_user: dict = Depends(auth.require_role(["doctor"]))
):
    """List all patients for doctor to view"""
    patients = []
    async for patient in patients_collection.find():
        patient["id"] = str(patient.pop("_id"))
        patients.append(patient)
    return patients

@router.get("/patients/{patient_id}")
async def get_patient_details(
    patient_id: str,
    current_user: dict = Depends(auth.require_role(["doctor"]))
):
    # Convert string ID to ObjectId
    try:
        object_id = ObjectId(patient_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid patient ID format")
    
    patient = await patients_collection.find_one({"_id": object_id})
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    appointments = []
    async for apt in appointments_collection.find({"patient_id": patient_id}):
        apt["id"] = str(apt.pop("_id"))
        appointments.append(apt)
    
    reports = []
    async for report in reports_collection.find({"patient_id": patient_id}):
        report["id"] = str(report.pop("_id"))
        reports.append(report)
    
    patient["id"] = str(patient.pop("_id"))
    
    return {
        "patient": patient,
        "appointments": appointments,
        "reports": reports
    }

@router.get("/ai-analysis/{patient_id}")
async def get_ai_analysis(
    patient_id: str,
    current_user: dict = Depends(auth.require_role(["doctor"]))
):
    # Convert string ID to ObjectId
    try:
        object_id = ObjectId(patient_id)
    except:
        raise HTTPException(status_code=400, detail="Invalid patient ID format")
    
    patient = await patients_collection.find_one({"_id": object_id})
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    appointments = []
    async for apt in appointments_collection.find({"patient_id": patient_id}):
        appointments.append({"date": str(apt["appointment_date"]), "notes": apt.get("notes")})
    
    reports = []
    report_analyses = []
    async for report in reports_collection.find({"patient_id": patient_id}):
        report_info = {"type": report["report_type"], "date": str(report["uploaded_at"])}
        reports.append(report_info)
        
        # Analyze report images/PDFs using Gemini Vision
        file_path = report["file_path"]
        file_type = report["file_type"].lower()
        
        if file_type in ['jpg', 'jpeg', 'png']:
            # Analyze image reports (X-rays, scans, lab reports)
            from gemini_service import analyze_report_image
            analysis = analyze_report_image(file_path, report["report_type"])
            report_analyses.append(analysis)
        else:
            report_analyses.append("PDF report - manual review recommended")
    
    patient_data = {
        "name": patient["name"],
        "age": patient["age"],
        "gender": patient["gender"],
        "history": appointments
    }
    
    analysis = analyze_patient_history(patient_data, reports, report_analyses)
    return {
        "analysis": analysis,
        "report_analyses": report_analyses  # Individual report analyses
    }

@router.post("/prescriptions", response_model=schemas.Prescription)
async def create_prescription(
    prescription: schemas.PrescriptionCreate,
    current_user: dict = Depends(auth.require_role(["doctor"]))
):
    """Create a new prescription for a patient"""
    # Get doctor's profile to get doctor_id
    doctor = await doctors_collection.find_one({"user_id": current_user["_id"]})
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor profile not found")
    
    prescription_data = {
        "patient_id": prescription.patient_id,
        "doctor_id": str(doctor["_id"]),
        "appointment_id": prescription.appointment_id,
        "medicines": [med.dict() for med in prescription.medicines],
        "diagnosis": prescription.diagnosis,
        "notes": prescription.notes,
        "created_at": datetime.utcnow()
    }
    
    result = await prescriptions_collection.insert_one(prescription_data)
    created_prescription = await prescriptions_collection.find_one({"_id": result.inserted_id})
    created_prescription["id"] = str(created_prescription.pop("_id"))
    
    return created_prescription

@router.get("/prescriptions/patient/{patient_id}")
async def get_patient_prescriptions(
    patient_id: str,
    current_user: dict = Depends(auth.require_role(["doctor"]))
):
    """Get all prescriptions for a patient"""
    prescriptions = []
    async for presc in prescriptions_collection.find({"patient_id": patient_id}).sort("created_at", -1):
        presc["id"] = str(presc.pop("_id"))
        prescriptions.append(presc)
    return prescriptions
