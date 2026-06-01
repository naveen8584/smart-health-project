from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from bson import ObjectId
from pathlib import Path
import auth
from database import reports_collection, patients_collection

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/{report_id}/view")
async def view_report(
    report_id: str,
    current_user: dict = Depends(auth.get_current_user)
):
    """Get report file for viewing - accessible by admin, doctor, and patient"""
    try:
        report = await reports_collection.find_one({"_id": ObjectId(report_id)})
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        # Check authorization
        if current_user["role"] == "patient":
            # Patient can only view their own reports
            patient = await patients_collection.find_one({"user_id": current_user["_id"]})
            if not patient or str(patient["_id"]) != report["patient_id"]:
                raise HTTPException(status_code=403, detail="Not authorized to view this report")
        
        file_path = Path(report["file_path"])
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Report file not found")
        
        # Determine media type
        file_ext = report['file_type'].lower()
        if file_ext == 'pdf':
            media_type = "application/pdf"
        elif file_ext in ['jpg', 'jpeg']:
            media_type = "image/jpeg"
        elif file_ext == 'png':
            media_type = "image/png"
        else:
            media_type = "application/octet-stream"
        
        return FileResponse(
            path=str(file_path),
            media_type=media_type,
            filename=file_path.name
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
