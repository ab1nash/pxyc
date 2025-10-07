"""
Clinical Documentation API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.session_service import SessionService
from app.core.auth_core.auth_middleware import (
    get_current_auth_context,
    get_db_for_auth_context,
    AuthContext,
)

router = APIRouter()

# Request/Response models
class ClinicalDocumentationRequest(BaseModel):
    assessment: str
    diagnosis: str
    treatment_plan: str
    notes: Optional[str] = None
    dsm_codes: Optional[List[dict]] = None
    icd_codes: Optional[List[dict]] = None
    cpt_codes: Optional[List[str]] = None
    modifiers: Optional[List[str]] = None

class ClinicalDocumentationResponse(BaseModel):
    id: str
    patient_id: str
    patient_name: str
    doctor_id: str
    doctor_name: str
    session_date: str
    session_time: str
    duration: int
    service_type: str
    is_telehealth: bool
    assessment: str
    diagnosis: str
    treatment_plan: str
    notes: Optional[str]
    cpt_codes: Optional[List[str]]
    dsm_codes: Optional[List[dict]]
    icd_codes: Optional[List[dict]]
    modifiers: Optional[List[str]]
    is_coded: bool
    is_ready_for_claim: bool
    suggested_cpt_codes: Optional[List[dict]]
    created_at: str
    updated_at: str

class CPTSuggestionRequest(BaseModel):
    session_duration: int
    service_type: str
    is_telehealth: bool = False
    assessment: Optional[str] = None
    diagnosis: Optional[str] = None


@router.post("/sessions/{session_id}/documentation", response_model=ClinicalDocumentationResponse)
async def add_clinical_documentation(
    session_id: str,
    documentation: ClinicalDocumentationRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Add clinical documentation to a session"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)

        # Get the session
        session = session_service.get_session(session_id, clinic_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        # Update session with clinical documentation
        update_data = {
            "assessment": documentation.assessment,
            "diagnosis": documentation.diagnosis,
            "treatment_plan": documentation.treatment_plan,
            "notes": documentation.notes,
            "dsm_codes": documentation.dsm_codes or [],
            "icd_codes": documentation.icd_codes or [],
            "modifiers": documentation.modifiers or [],
            "is_coded": True,
        }

        # Add CPT codes if provided
        if documentation.cpt_codes:
            update_data["cpt_code"] = documentation.cpt_codes[0] if documentation.cpt_codes else None
            update_data["is_ready_for_claim"] = True

        # Update the session
        updated_session = session_service.update_session(session_id, clinic_id, update_data)

        # Get suggested CPT codes
        suggested_cpt_codes = session_service.suggest_cpt_codes(
            updated_session.duration,
            updated_session.service_type,
            updated_session.is_telehealth,
            documentation.assessment,
            documentation.diagnosis,
        )

        # Get patient and doctor info
        from app.services.patient_service import PatientService
        from app.models.database_models import User

        patient_service = PatientService(db)
        patient = patient_service.get_patient(updated_session.patient_id, clinic_id)
        patient_name = f"{patient.first_name} {patient.last_name}" if patient else "Unknown Patient"

        doctor = db.query(User).filter(User.id == updated_session.doctor_id).first()
        doctor_name = doctor.full_name if doctor else "Unknown Doctor"

        return ClinicalDocumentationResponse(
            id=updated_session.id,
            patient_id=updated_session.patient_id,
            patient_name=patient_name,
            doctor_id=updated_session.doctor_id,
            doctor_name=doctor_name,
            session_date=updated_session.session_date.date().isoformat(),
            session_time=updated_session.session_date.time().strftime("%H:%M"),
            duration=updated_session.duration,
            service_type=updated_session.service_type,
            is_telehealth=updated_session.is_telehealth,
            assessment=updated_session.assessment,
            diagnosis=updated_session.diagnosis,
            treatment_plan=updated_session.treatment_plan,
            notes=updated_session.notes,
            cpt_codes=documentation.cpt_codes,
            dsm_codes=updated_session.dsm_codes,
            icd_codes=updated_session.icd_codes,
            modifiers=updated_session.modifiers,
            is_coded=updated_session.is_coded,
            is_ready_for_claim=updated_session.is_ready_for_claim,
            suggested_cpt_codes=suggested_cpt_codes,
            created_at=updated_session.created_at.isoformat(),
            updated_at=updated_session.updated_at.isoformat(),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error adding clinical documentation: {str(e)}")


@router.get("/sessions/{session_id}/documentation", response_model=ClinicalDocumentationResponse)
async def get_clinical_documentation(
    session_id: str,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get clinical documentation for a session"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)

        # Get the session
        session = session_service.get_session(session_id, clinic_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        # Get patient and doctor info
        from app.services.patient_service import PatientService
        from app.models.database_models import User

        patient_service = PatientService(db)
        patient = patient_service.get_patient(session.patient_id, clinic_id)
        patient_name = f"{patient.first_name} {patient.last_name}" if patient else "Unknown Patient"

        doctor = db.query(User).filter(User.id == session.doctor_id).first()
        doctor_name = doctor.full_name if doctor else "Unknown Doctor"

        # Get suggested CPT codes
        suggested_cpt_codes = session_service.suggest_cpt_codes(
            session.duration,
            session.service_type,
            session.is_telehealth,
            session.assessment,
            session.diagnosis,
        )

        return ClinicalDocumentationResponse(
            id=session.id,
            patient_id=session.patient_id,
            patient_name=patient_name,
            doctor_id=session.doctor_id,
            doctor_name=doctor_name,
            session_date=session.session_date.date().isoformat(),
            session_time=session.session_date.time().strftime("%H:%M"),
            duration=session.duration,
            service_type=session.service_type,
            is_telehealth=session.is_telehealth,
            assessment=session.assessment,
            diagnosis=session.diagnosis,
            treatment_plan=session.treatment_plan,
            notes=session.notes,
            cpt_codes=[session.cpt_code] if session.cpt_code else [],
            dsm_codes=session.dsm_codes,
            icd_codes=session.icd_codes,
            modifiers=session.modifiers,
            is_coded=session.is_coded,
            is_ready_for_claim=session.is_ready_for_claim,
            suggested_cpt_codes=suggested_cpt_codes,
            created_at=session.created_at.isoformat(),
            updated_at=session.updated_at.isoformat(),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting clinical documentation: {str(e)}")


@router.put("/sessions/{session_id}/documentation", response_model=ClinicalDocumentationResponse)
async def update_clinical_documentation(
    session_id: str,
    documentation: ClinicalDocumentationRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Update clinical documentation for a session"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)

        # Get the session
        session = session_service.get_session(session_id, clinic_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        # Update session with clinical documentation
        update_data = {
            "assessment": documentation.assessment,
            "diagnosis": documentation.diagnosis,
            "treatment_plan": documentation.treatment_plan,
            "notes": documentation.notes,
            "dsm_codes": documentation.dsm_codes or [],
            "icd_codes": documentation.icd_codes or [],
            "modifiers": documentation.modifiers or [],
            "is_coded": True,
        }

        # Add CPT codes if provided
        if documentation.cpt_codes:
            update_data["cpt_code"] = documentation.cpt_codes[0] if documentation.cpt_codes else None
            update_data["is_ready_for_claim"] = True

        # Update the session
        updated_session = session_service.update_session(session_id, clinic_id, update_data)

        # Get suggested CPT codes
        suggested_cpt_codes = session_service.suggest_cpt_codes(
            updated_session.duration,
            updated_session.service_type,
            updated_session.is_telehealth,
            documentation.assessment,
            documentation.diagnosis,
        )

        # Get patient and doctor info
        from app.services.patient_service import PatientService
        from app.models.database_models import User

        patient_service = PatientService(db)
        patient = patient_service.get_patient(updated_session.patient_id, clinic_id)
        patient_name = f"{patient.first_name} {patient.last_name}" if patient else "Unknown Patient"

        doctor = db.query(User).filter(User.id == updated_session.doctor_id).first()
        doctor_name = doctor.full_name if doctor else "Unknown Doctor"

        return ClinicalDocumentationResponse(
            id=updated_session.id,
            patient_id=updated_session.patient_id,
            patient_name=patient_name,
            doctor_id=updated_session.doctor_id,
            doctor_name=doctor_name,
            session_date=updated_session.session_date.date().isoformat(),
            session_time=updated_session.session_date.time().strftime("%H:%M"),
            duration=updated_session.duration,
            service_type=updated_session.service_type,
            is_telehealth=updated_session.is_telehealth,
            assessment=updated_session.assessment,
            diagnosis=updated_session.diagnosis,
            treatment_plan=updated_session.treatment_plan,
            notes=updated_session.notes,
            cpt_codes=documentation.cpt_codes,
            dsm_codes=updated_session.dsm_codes,
            icd_codes=updated_session.icd_codes,
            modifiers=updated_session.modifiers,
            is_coded=updated_session.is_coded,
            is_ready_for_claim=updated_session.is_ready_for_claim,
            suggested_cpt_codes=suggested_cpt_codes,
            created_at=updated_session.created_at.isoformat(),
            updated_at=updated_session.updated_at.isoformat(),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating clinical documentation: {str(e)}")


@router.post("/suggest-cpt-codes")
async def suggest_cpt_codes(
    request: CPTSuggestionRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Suggest CPT codes based on session details"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)

        suggestions = session_service.suggest_cpt_codes(
            request.session_duration,
            request.service_type,
            request.is_telehealth,
            request.assessment,
            request.diagnosis
        )

        return {"suggested_cpt_codes": suggestions}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error suggesting CPT codes: {str(e)}")


@router.get("/patients/{patient_id}/documentation", response_model=List[ClinicalDocumentationResponse])
async def get_patient_documentation(
    patient_id: str,
    skip: int = 0,
    limit: int = 100,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get all clinical documentation for a patient"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)

        # Get sessions for the patient
        sessions = session_service.get_sessions(clinic_id, skip, limit, patient_id)

        # Get patient and doctor info
        from app.services.patient_service import PatientService
        from app.models.database_models import User

        patient_service = PatientService(db)
        patient = patient_service.get_patient(patient_id, clinic_id)
        patient_name = f"{patient.first_name} {patient.last_name}" if patient else "Unknown Patient"

        documentation_list = []
        for session in sessions:
            doctor = db.query(User).filter(User.id == session.doctor_id).first()
            doctor_name = doctor.full_name if doctor else "Unknown Doctor"

            # Get suggested CPT codes
            suggested_cpt_codes = session_service.suggest_cpt_codes(
                session.duration,
                session.service_type,
                session.is_telehealth,
                session.assessment,
                session.diagnosis,
            )

            documentation_list.append(
                ClinicalDocumentationResponse(
                    id=session.id,
                    patient_id=session.patient_id,
                    patient_name=patient_name,
                    doctor_id=session.doctor_id,
                    doctor_name=doctor_name,
                    session_date=session.session_date.date().isoformat(),
                    session_time=session.session_date.time().strftime("%H:%M"),
                    duration=session.duration,
                    service_type=session.service_type,
                    is_telehealth=session.is_telehealth,
                    assessment=session.assessment,
                    diagnosis=session.diagnosis,
                    treatment_plan=session.treatment_plan,
                    notes=session.notes,
                    cpt_codes=[session.cpt_code] if session.cpt_code else [],
                    dsm_codes=session.dsm_codes,
                    icd_codes=session.icd_codes,
                    modifiers=session.modifiers,
                    is_coded=session.is_coded,
                    is_ready_for_claim=session.is_ready_for_claim,
                    suggested_cpt_codes=suggested_cpt_codes,
                    created_at=session.created_at.isoformat(),
                    updated_at=session.updated_at.isoformat(),
                )
            )

        return documentation_list

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting patient documentation: {str(e)}")
