from fastapi import APIRouter, Depends, HTTPException
import auth
from database import patients_collection, appointments_collection, reports_collection
from gemini_service import generate_patient_summary

router = APIRouter(prefix="/patient", tags=["Patient"])

@router.get("/dashboard")
async def patient_dashboard(
    current_user: dict = Depends(auth.require_role(["patient"]))
):
    patient = await patients_collection.find_one({"user_id": current_user["_id"]})
    
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")
    
    patient_id = str(patient["_id"])
    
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

@router.get("/ai-summary")
async def get_patient_summary(
    current_user: dict = Depends(auth.require_role(["patient"]))
):
    patient = await patients_collection.find_one({"user_id": current_user["_id"]})
    patient_id = str(patient["_id"])
    
    appointments = []
    async for apt in appointments_collection.find({"patient_id": patient_id}):
        appointments.append({"date": apt["appointment_date"], "notes": apt.get("notes")})
    
    reports = []
    async for report in reports_collection.find({"patient_id": patient_id}):
        reports.append({"type": report["report_type"], "date": report["uploaded_at"]})
    
    summary = generate_patient_summary(appointments, reports)
    return {"summary": summary}
