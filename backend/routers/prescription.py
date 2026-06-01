from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
import auth
from database import prescriptions_collection, doctors_collection

router = APIRouter(prefix="/prescriptions", tags=["Prescriptions"])

@router.get("/patient/{patient_id}")
async def get_patient_prescriptions(
    patient_id: str,
    current_user: dict = Depends(auth.get_current_user)
):
    """Get all prescriptions for a patient - accessible by admin, doctor, and patient"""
    # Patients can only view their own prescriptions
    if current_user["role"] == "patient":
        from database import patients_collection
        patient = await patients_collection.find_one({"user_id": current_user["_id"]})
        if not patient or str(patient["_id"]) != patient_id:
            raise HTTPException(status_code=403, detail="Not authorized to view these prescriptions")
    
    prescriptions = []
    async for presc in prescriptions_collection.find({"patient_id": patient_id}).sort("created_at", -1):
        presc["id"] = str(presc.pop("_id"))
        
        # Get doctor name
        try:
            doctor = await doctors_collection.find_one({"_id": ObjectId(presc["doctor_id"])})
            presc["doctor_name"] = doctor["name"] if doctor else "Unknown"
        except:
            presc["doctor_name"] = "Unknown"
        
        prescriptions.append(presc)
    
    return prescriptions
