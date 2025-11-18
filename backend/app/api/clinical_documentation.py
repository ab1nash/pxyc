"""
Clinical Documentation API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session
import json

from app.database import get_db
from app.services.session_service import SessionService
from app.utils.entity_mappers import get_patient_name
from app.core.auth_core.auth_middleware import (
    get_current_auth_context,
    get_db_for_auth_context,
    AuthContext,
)

router = APIRouter()

# Request/Response models
class ClinicalDocumentationRequest(BaseModel):
    assessment: Optional[str] = None
    diagnosis: Optional[str] = None
    treatment_plan: Optional[str] = None
    notes: Optional[str] = None
    dsm_codes: Optional[List[dict]] = None
    icd_codes: Optional[List[dict]] = None
    cpt_codes: Optional[List] = None  # Can be List[str] or List[dict]
    modifiers: Optional[List[str]] = None

    # Enhanced documentation fields (AI Phase 2)
    audio_transcript: Optional[str] = None
    mental_status_exam: Optional[dict] = None
    risk_assessment: Optional[dict] = None
    subjective_report: Optional[str] = None
    interventions_used: Optional[List[str]] = None
    content_of_therapy: Optional[str] = None
    progress_toward_goals: Optional[str] = None
    clinical_summary: Optional[str] = None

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
    cpt_codes: Optional[List] = None  # Can be List[str] or List[dict]
    dsm_codes: Optional[List[dict]] = None
    icd_codes: Optional[List[dict]] = None
    modifiers: Optional[List[str]] = None
    is_coded: bool
    is_ready_for_claim: bool
    suggested_cpt_codes: Optional[List[dict]]
    created_at: str
    updated_at: str

    # Enhanced documentation fields (returned when present)
    audio_transcript: Optional[str] = None
    mental_status_exam: Optional[dict] = None
    risk_assessment: Optional[dict] = None
    subjective_report: Optional[str] = None
    interventions_used: Optional[List[str]] = None
    content_of_therapy: Optional[str] = None
    progress_toward_goals: Optional[str] = None
    clinical_summary: Optional[str] = None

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

        # Build composite note if enhanced fields are present
        has_enhanced_fields = any(
            [
                documentation.audio_transcript,
                documentation.mental_status_exam,
                documentation.risk_assessment,
                documentation.subjective_report,
                documentation.interventions_used,
                documentation.content_of_therapy,
                documentation.progress_toward_goals,
            ]
        )

        # Prepare notes field
        notes_value = documentation.notes
        if has_enhanced_fields:
            # Store as composite note JSON
            composite_note = {
                "composite_note": {
                    "audio_transcript": documentation.audio_transcript,
                    "mental_status_exam": documentation.mental_status_exam,
                    "risk_assessment": documentation.risk_assessment,
                    "subjective_report": documentation.subjective_report,
                    "interventions_used": documentation.interventions_used,
                    "content_of_therapy": documentation.content_of_therapy,
                    "progress_toward_goals": documentation.progress_toward_goals,
                    "clinical_summary": documentation.clinical_summary,
                    "cpt_codes": documentation.cpt_codes,  # CPT codes with descriptions
                    "dsm_codes": documentation.dsm_codes,  # DSM codes with descriptions
                    "icd_codes": documentation.icd_codes,  # ICD codes with descriptions
                },
                "legacy_notes": documentation.notes or "",
            }
            notes_value = json.dumps(composite_note)

        # Update session with clinical documentation
        update_data = {
            "assessment": documentation.assessment or "",
            "diagnosis": documentation.diagnosis or "",
            "treatment_plan": documentation.treatment_plan or "",
            "notes": notes_value or "",
            "dsm_codes": documentation.dsm_codes or [],
            "icd_codes": documentation.icd_codes or [],
            "modifiers": documentation.modifiers or [],
            "is_coded": (
                True if (documentation.diagnosis or documentation.cpt_codes) else False
            ),
        }

        # Helper function to extract first code from code list (handles both string and object format)
        def extract_first_code(code_list):
            """Extract first code from list, handling both string and object formats"""
            if not code_list:
                return None
            first_item = code_list[0]
            if isinstance(first_item, dict):
                return first_item.get("code")
            return first_item

        # Handle CPT codes (handles both string and object formats)
        # Always set cpt_code field - either to first code or None if list is empty
        if documentation.cpt_codes is not None:
            extracted_code = extract_first_code(documentation.cpt_codes)
            update_data["cpt_code"] = extracted_code
            update_data["is_ready_for_claim"] = True if extracted_code else False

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
        patient_name = get_patient_name(patient)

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
            assessment=updated_session.assessment or "",
            diagnosis=updated_session.diagnosis or "",
            treatment_plan=updated_session.treatment_plan or "",
            notes=documentation.notes or "",  # Return the plain notes, not the JSON
            cpt_codes=documentation.cpt_codes,
            dsm_codes=updated_session.dsm_codes,
            icd_codes=updated_session.icd_codes,
            modifiers=updated_session.modifiers,
            is_coded=updated_session.is_coded,
            is_ready_for_claim=updated_session.is_ready_for_claim,
            suggested_cpt_codes=suggested_cpt_codes,
            created_at=updated_session.created_at.isoformat(),
            updated_at=updated_session.updated_at.isoformat(),
            # Return enhanced fields from the request
            audio_transcript=documentation.audio_transcript,
            mental_status_exam=documentation.mental_status_exam,
            risk_assessment=documentation.risk_assessment,
            subjective_report=documentation.subjective_report,
            interventions_used=documentation.interventions_used,
            content_of_therapy=documentation.content_of_therapy,
            progress_toward_goals=documentation.progress_toward_goals,
            clinical_summary=documentation.clinical_summary,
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
        patient_name = get_patient_name(patient)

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

        # Try to unpack composite note if it exists
        composite_note_data = {}
        notes_display = session.notes

        if session.notes:
            try:
                parsed_notes = json.loads(session.notes)
                if isinstance(parsed_notes, dict) and "composite_note" in parsed_notes:
                    # Extract composite note fields
                    composite = parsed_notes.get("composite_note", {})
                    composite_note_data = {
                        "audio_transcript": composite.get("audio_transcript"),
                        "mental_status_exam": composite.get("mental_status_exam"),
                        "risk_assessment": composite.get("risk_assessment"),
                        "subjective_report": composite.get("subjective_report"),
                        "interventions_used": composite.get("interventions_used"),
                        "content_of_therapy": composite.get("content_of_therapy"),
                        "progress_toward_goals": composite.get("progress_toward_goals"),
                        "clinical_summary": composite.get("clinical_summary"),
                        "cpt_codes_from_composite": composite.get(
                            "cpt_codes"
                        ),  # CPT codes with descriptions
                        "dsm_codes_from_composite": composite.get(
                            "dsm_codes"
                        ),  # DSM codes with descriptions
                        "icd_codes_from_composite": composite.get(
                            "icd_codes"
                        ),  # ICD codes with descriptions
                    }
                    # Use legacy notes for display
                    notes_display = parsed_notes.get("legacy_notes", "")
            except (json.JSONDecodeError, AttributeError):
                # Not JSON or invalid format, use as-is
                pass

        # Helper function to get codes from composite note or session, preferring composite
        def get_codes_response(composite_key, session_attr, session_code_field=None):
            """Get codes from composite note if available, otherwise from session

            Args:
                composite_key: Key in composite_note_data (e.g., 'cpt_codes_from_composite')
                session_attr: Session attribute for structured codes (e.g., session.icd_codes)
                session_code_field: Optional single code field (e.g., session.cpt_code)
            """
            codes = composite_note_data.pop(composite_key, None)
            if codes:
                return codes
            if session_code_field:
                return [session_code_field] if session_code_field else []
            return session_attr or []

        # Use codes from composite note if available, otherwise fall back to session fields
        cpt_codes_response = get_codes_response(
            "cpt_codes_from_composite", None, session.cpt_code
        )
        dsm_codes_response = get_codes_response(
            "dsm_codes_from_composite", session.dsm_codes
        )
        icd_codes_response = get_codes_response(
            "icd_codes_from_composite", session.icd_codes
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
            assessment=session.assessment or "",
            diagnosis=session.diagnosis or "",
            treatment_plan=session.treatment_plan or "",
            notes=notes_display or "",
            cpt_codes=cpt_codes_response,
            dsm_codes=dsm_codes_response,
            icd_codes=icd_codes_response,
            modifiers=session.modifiers or [],
            is_coded=session.is_coded,
            is_ready_for_claim=session.is_ready_for_claim,
            suggested_cpt_codes=suggested_cpt_codes,
            created_at=session.created_at.isoformat(),
            updated_at=session.updated_at.isoformat(),
            **composite_note_data,  # Unpack enhanced fields if present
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

        # Build composite note if enhanced fields are present
        has_enhanced_fields = any(
            [
                documentation.audio_transcript,
                documentation.mental_status_exam,
                documentation.risk_assessment,
                documentation.subjective_report,
                documentation.interventions_used,
                documentation.content_of_therapy,
                documentation.progress_toward_goals,
            ]
        )

        # Prepare notes field
        notes_value = documentation.notes
        if has_enhanced_fields:
            # Store as composite note JSON
            composite_note = {
                "composite_note": {
                    "audio_transcript": documentation.audio_transcript,
                    "mental_status_exam": documentation.mental_status_exam,
                    "risk_assessment": documentation.risk_assessment,
                    "subjective_report": documentation.subjective_report,
                    "interventions_used": documentation.interventions_used,
                    "content_of_therapy": documentation.content_of_therapy,
                    "progress_toward_goals": documentation.progress_toward_goals,
                    "clinical_summary": documentation.clinical_summary,
                    "cpt_codes": documentation.cpt_codes,  # CPT codes with descriptions
                    "dsm_codes": documentation.dsm_codes,  # DSM codes with descriptions
                    "icd_codes": documentation.icd_codes,  # ICD codes with descriptions
                },
                "legacy_notes": documentation.notes or "",
            }
            notes_value = json.dumps(composite_note)

        # Update session with clinical documentation
        update_data = {
            "assessment": documentation.assessment or "",
            "diagnosis": documentation.diagnosis or "",
            "treatment_plan": documentation.treatment_plan or "",
            "notes": notes_value or "",
            "dsm_codes": documentation.dsm_codes or [],
            "icd_codes": documentation.icd_codes or [],
            "modifiers": documentation.modifiers or [],
            "is_coded": (
                True if (documentation.diagnosis or documentation.cpt_codes) else False
            ),
        }

        # Helper function to extract first code from code list (handles both string and object format)
        def extract_first_code(code_list):
            """Extract first code from list, handling both string and object formats"""
            if not code_list:
                return None
            first_item = code_list[0]
            if isinstance(first_item, dict):
                return first_item.get("code")
            return first_item

        # Handle CPT codes (handles both string and object formats)
        # Always set cpt_code field - either to first code or None if list is empty
        if documentation.cpt_codes is not None:
            extracted_code = extract_first_code(documentation.cpt_codes)
            update_data["cpt_code"] = extracted_code
            update_data["is_ready_for_claim"] = True if extracted_code else False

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
        patient_name = get_patient_name(patient)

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
            assessment=updated_session.assessment or "",
            diagnosis=updated_session.diagnosis or "",
            treatment_plan=updated_session.treatment_plan or "",
            notes=documentation.notes or "",  # Return the plain notes, not the JSON
            cpt_codes=documentation.cpt_codes,
            dsm_codes=updated_session.dsm_codes,
            icd_codes=updated_session.icd_codes,
            modifiers=updated_session.modifiers,
            is_coded=updated_session.is_coded,
            is_ready_for_claim=updated_session.is_ready_for_claim,
            suggested_cpt_codes=suggested_cpt_codes,
            created_at=updated_session.created_at.isoformat(),
            updated_at=updated_session.updated_at.isoformat(),
            # Return enhanced fields from the request
            audio_transcript=documentation.audio_transcript,
            mental_status_exam=documentation.mental_status_exam,
            risk_assessment=documentation.risk_assessment,
            subjective_report=documentation.subjective_report,
            interventions_used=documentation.interventions_used,
            content_of_therapy=documentation.content_of_therapy,
            progress_toward_goals=documentation.progress_toward_goals,
            clinical_summary=documentation.clinical_summary,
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
        patient_name = get_patient_name(patient)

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
