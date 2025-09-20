"""
Patient API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel

from app.models.patient import Patient
from app.core.data_core.data_schema import Demographics, InsuranceInfo, PreAuthorization

router = APIRouter()

# Request/Response models
class PatientCreateRequest(BaseModel):
    demographics: Demographics
    insurance: InsuranceInfo
    notes: Optional[str] = None

class PatientUpdateRequest(BaseModel):
    demographics: Optional[Demographics] = None
    insurance: Optional[InsuranceInfo] = None
    notes: Optional[str] = None

class PatientResponse(BaseModel):
    id: str
    demographics: Demographics
    insurance: InsuranceInfo
    pre_auths: List[PreAuthorization]
    notes: Optional[str]
    created_at: str
    updated_at: str

# Mock data store for now (will be replaced with database)
patients_db = {}

@router.post("/", response_model=PatientResponse)
async def create_patient(patient_data: PatientCreateRequest, clinic_id: str = "default_clinic"):
    """Create a new patient"""
    try:
        patient = Patient(
            clinic_id=clinic_id,
            demographics=patient_data.demographics,
            insurance=patient_data.insurance,
            notes=patient_data.notes
        )
        
        if not patient.validate_data():
            raise HTTPException(status_code=400, detail="Invalid patient data")
        
        patients_db[patient.id] = patient
        
        return PatientResponse(
            id=patient.id,
            demographics=patient.demographics,
            insurance=patient.insurance,
            pre_auths=patient.pre_auths,
            notes=patient.notes,
            created_at=patient.created_at.isoformat(),
            updated_at=patient.updated_at.isoformat()
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating patient: {str(e)}")

@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(patient_id: str, clinic_id: str = "default_clinic"):
    """Get patient by ID"""
    if patient_id not in patients_db:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    patient = patients_db[patient_id]
    if patient.clinic_id != clinic_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return PatientResponse(
        id=patient.id,
        demographics=patient.demographics,
        insurance=patient.insurance,
        pre_auths=patient.pre_auths,
        notes=patient.notes,
        created_at=patient.created_at.isoformat(),
        updated_at=patient.updated_at.isoformat()
    )

@router.get("/", response_model=List[PatientResponse])
async def list_patients(clinic_id: str = "default_clinic", skip: int = 0, limit: int = 100):
    """List all patients for a clinic"""
    clinic_patients = [
        patient for patient in patients_db.values() 
        if patient.clinic_id == clinic_id
    ]
    
    return [
        PatientResponse(
            id=patient.id,
            demographics=patient.demographics,
            insurance=patient.insurance,
            pre_auths=patient.pre_auths,
            notes=patient.notes,
            created_at=patient.created_at.isoformat(),
            updated_at=patient.updated_at.isoformat()
        )
        for patient in clinic_patients[skip:skip + limit]
    ]

@router.put("/{patient_id}", response_model=PatientResponse)
async def update_patient(patient_id: str, patient_data: PatientUpdateRequest, clinic_id: str = "default_clinic"):
    """Update patient information"""
    if patient_id not in patients_db:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    patient = patients_db[patient_id]
    if patient.clinic_id != clinic_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    try:
        # Update demographics if provided
        if patient_data.demographics:
            patient.demographics = patient_data.demographics
        
        # Update insurance if provided
        if patient_data.insurance:
            patient.insurance = patient_data.insurance
        
        # Update notes if provided
        if patient_data.notes is not None:
            patient.notes = patient_data.notes
        
        patient.update_timestamp()
        
        if not patient.validate_data():
            raise HTTPException(status_code=400, detail="Invalid patient data")
        
        patients_db[patient_id] = patient
        
        return PatientResponse(
            id=patient.id,
            demographics=patient.demographics,
            insurance=patient.insurance,
            pre_auths=patient.pre_auths,
            notes=patient.notes,
            created_at=patient.created_at.isoformat(),
            updated_at=patient.updated_at.isoformat()
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating patient: {str(e)}")

@router.delete("/{patient_id}")
async def delete_patient(patient_id: str, clinic_id: str = "default_clinic"):
    """Delete patient"""
    if patient_id not in patients_db:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    patient = patients_db[patient_id]
    if patient.clinic_id != clinic_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    del patients_db[patient_id]
    return {"message": "Patient deleted successfully"}

@router.get("/{patient_id}/pre-auths", response_model=List[PreAuthorization])
async def get_patient_pre_auths(patient_id: str, clinic_id: str = "default_clinic"):
    """Get patient's pre-authorizations"""
    if patient_id not in patients_db:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    patient = patients_db[patient_id]
    if patient.clinic_id != clinic_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return patient.pre_auths

@router.post("/{patient_id}/pre-auths", response_model=PreAuthorization)
async def add_pre_auth(patient_id: str, pre_auth: PreAuthorization, clinic_id: str = "default_clinic"):
    """Add pre-authorization to patient"""
    if patient_id not in patients_db:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    patient = patients_db[patient_id]
    if patient.clinic_id != clinic_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    try:
        if not pre_auth.validate_data():
            raise HTTPException(status_code=400, detail="Invalid pre-authorization data")
        
        patient.pre_auths.append(pre_auth)
        patient.update_timestamp()
        patients_db[patient_id] = patient
        
        return pre_auth
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error adding pre-authorization: {str(e)}")
