"""
Session API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session
import logging

from app.database import get_db
from app.services.session_service import SessionService
from app.core.auth_core.auth_middleware import (
    get_current_auth_context,
    get_db_for_auth_context,
    AuthContext,
)

logger = logging.getLogger(__name__)

router = APIRouter()

# Request/Response models
class SessionCreateRequest(BaseModel):
    patient_id: str
    doctor_id: str
    session_date: str  # ISO format
    duration: int
    service_type: str
    is_telehealth: bool = False
    assessment: str
    diagnosis: str
    treatment_plan: str
    notes: Optional[str] = None

class SessionUpdateRequest(BaseModel):
    session_date: Optional[str] = None
    duration: Optional[int] = None
    service_type: Optional[str] = None
    is_telehealth: Optional[bool] = None
    assessment: Optional[str] = None
    diagnosis: Optional[str] = None
    treatment_plan: Optional[str] = None
    notes: Optional[str] = None

class SessionCodingRequest(BaseModel):
    cpt_code: str
    dsm_codes: Optional[List] = None  # Can be List[str] or List[dict]
    icd_codes: Optional[List] = None  # Can be List[str] or List[dict]
    modifiers: Optional[List[str]] = None
    cpt_code_manual: bool = True

class SessionResponse(BaseModel):
    id: str
    patient_id: str
    doctor_id: str
    session_date: str
    duration: int
    service_type: str
    is_telehealth: bool
    assessment: str
    diagnosis: str
    treatment_plan: str
    notes: Optional[str]
    cpt_code: Optional[str]
    cpt_code_manual: bool
    dsm_codes: Optional[List] = (
        None  # Can be List[str] or List[dict] for backward compatibility
    )
    icd_codes: Optional[List] = (
        None  # Can be List[str] or List[dict] for backward compatibility
    )
    modifiers: Optional[List[str]] = None
    is_coded: bool
    is_ready_for_claim: bool
    created_at: str
    updated_at: str


@router.post("/", response_model=SessionResponse)
async def create_session(
    session_data: SessionCreateRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Create a new session"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)

        # Convert session_data to dict
        session_dict = session_data.dict()

        # Validate data
        errors = session_service.validate_session_data(session_dict)
        if errors:
            raise HTTPException(status_code=400, detail=f"Validation errors: {', '.join(errors)}")

        session = session_service.create_session(clinic_id, session_dict)

        return SessionResponse(
            id=session.id,
            patient_id=session.patient_id,
            doctor_id=session.doctor_id,
            session_date=session.session_date.isoformat(),
            duration=session.duration,
            service_type=session.service_type,
            is_telehealth=session.is_telehealth,
            assessment=session.assessment,
            diagnosis=session.diagnosis,
            treatment_plan=session.treatment_plan,
            notes=session.notes,
            cpt_code=session.cpt_code,
            cpt_code_manual=session.cpt_code_manual,
            dsm_codes=session.dsm_codes,
            icd_codes=session.icd_codes,
            modifiers=session.modifiers,
            is_coded=session.is_coded,
            is_ready_for_claim=session.is_ready_for_claim,
            created_at=session.created_at.isoformat(),
            updated_at=session.updated_at.isoformat(),
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating session: {str(e)}")


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: str,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get session by ID"""
    clinic_id = auth_context.clinic_id
    session_service = SessionService(db)
    session = session_service.get_session(session_id, clinic_id)

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return SessionResponse(
        id=session.id,
        patient_id=session.patient_id,
        doctor_id=session.doctor_id,
        session_date=session.session_date.isoformat(),
        duration=session.duration,
        service_type=session.service_type,
        is_telehealth=session.is_telehealth,
        assessment=session.assessment,
        diagnosis=session.diagnosis,
        treatment_plan=session.treatment_plan,
        notes=session.notes,
        cpt_code=session.cpt_code,
        cpt_code_manual=session.cpt_code_manual,
        dsm_codes=session.dsm_codes,
        icd_codes=session.icd_codes,
        modifiers=session.modifiers,
        is_coded=session.is_coded,
        is_ready_for_claim=session.is_ready_for_claim,
        created_at=session.created_at.isoformat(),
        updated_at=session.updated_at.isoformat(),
    )


@router.get("/", response_model=List[SessionResponse])
async def list_sessions(
    skip: int = 0,
    limit: int = 100,
    patient_id: Optional[str] = None,
    doctor_id: Optional[str] = None,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """List sessions with optional filtering"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)
        sessions = session_service.get_sessions(
            clinic_id, skip, limit, patient_id, doctor_id
        )

        if not sessions:
            return []

        # Convert sessions to response models
        return [
            SessionResponse(
                id=session.id,
                patient_id=session.patient_id,
                doctor_id=session.doctor_id,
                session_date=session.session_date.isoformat(),
                duration=session.duration,
                service_type=session.service_type,
                is_telehealth=session.is_telehealth,
                assessment=session.assessment,
                diagnosis=session.diagnosis,
                treatment_plan=session.treatment_plan,
                notes=session.notes,
                cpt_code=session.cpt_code,
                cpt_code_manual=session.cpt_code_manual,
                dsm_codes=session.dsm_codes,
                icd_codes=session.icd_codes,
                modifiers=session.modifiers,
                is_coded=session.is_coded,
                is_ready_for_claim=session.is_ready_for_claim,
                created_at=session.created_at.isoformat(),
                updated_at=session.updated_at.isoformat(),
            )
            for session in sessions
        ]

    except Exception as e:
        logger.error(f"Error in list_sessions: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error retrieving sessions: {str(e)}"
        )


@router.put("/{session_id}", response_model=SessionResponse)
async def update_session(
    session_id: str,
    session_data: SessionUpdateRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Update session information"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)

        # Convert to dict and filter out None values
        update_dict = {k: v for k, v in session_data.dict().items() if v is not None}

        session = session_service.update_session(session_id, clinic_id, update_dict)

        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        return SessionResponse(
            id=session.id,
            patient_id=session.patient_id,
            doctor_id=session.doctor_id,
            session_date=session.session_date.isoformat(),
            duration=session.duration,
            service_type=session.service_type,
            is_telehealth=session.is_telehealth,
            assessment=session.assessment,
            diagnosis=session.diagnosis,
            treatment_plan=session.treatment_plan,
            notes=session.notes,
            cpt_code=session.cpt_code,
            cpt_code_manual=session.cpt_code_manual,
            dsm_codes=session.dsm_codes,
            icd_codes=session.icd_codes,
            modifiers=session.modifiers,
            is_coded=session.is_coded,
            is_ready_for_claim=session.is_ready_for_claim,
            created_at=session.created_at.isoformat(),
            updated_at=session.updated_at.isoformat(),
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating session: {str(e)}")


@router.post("/{session_id}/code")
async def code_session(
    session_id: str,
    coding_data: SessionCodingRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Code a session with medical codes"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)

        coding_dict = coding_data.dict()
        session = session_service.code_session(session_id, clinic_id, coding_dict)

        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        return {"message": "Session coded successfully", "session_id": session_id}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error coding session: {str(e)}")


@router.get("/uncoded/list", response_model=List[SessionResponse])
async def get_uncoded_sessions(
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get sessions that need coding"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)
        sessions = session_service.get_uncoded_sessions(clinic_id)

        if not sessions:
            return []

        # Convert sessions to response models
        return [
            SessionResponse(
                id=session.id,
                patient_id=session.patient_id,
                doctor_id=session.doctor_id,
                session_date=session.session_date.isoformat(),
                duration=session.duration,
                service_type=session.service_type,
                is_telehealth=session.is_telehealth,
                assessment=session.assessment,
                diagnosis=session.diagnosis,
                treatment_plan=session.treatment_plan,
                notes=session.notes,
                cpt_code=session.cpt_code,
                cpt_code_manual=session.cpt_code_manual,
                dsm_codes=session.dsm_codes,
                icd_codes=session.icd_codes,
                modifiers=session.modifiers,
                is_coded=session.is_coded,
                is_ready_for_claim=session.is_ready_for_claim,
                created_at=session.created_at.isoformat(),
                updated_at=session.updated_at.isoformat(),
            )
            for session in sessions
        ]

    except Exception as e:
        logger.error(f"Error in get_uncoded_sessions: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error retrieving uncoded sessions: {str(e)}"
        )


@router.get("/ready-for-claim/list", response_model=List[SessionResponse])
async def get_sessions_ready_for_claim(
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get sessions ready for claim generation"""
    try:
        clinic_id = auth_context.clinic_id
        session_service = SessionService(db)
        sessions = session_service.get_sessions_ready_for_claim(clinic_id)

        if not sessions:
            return []

        # Convert sessions to response models
        return [
            SessionResponse(
                id=session.id,
                patient_id=session.patient_id,
                doctor_id=session.doctor_id,
                session_date=session.session_date.isoformat(),
                duration=session.duration,
                service_type=session.service_type,
                is_telehealth=session.is_telehealth,
                assessment=session.assessment,
                diagnosis=session.diagnosis,
                treatment_plan=session.treatment_plan,
                notes=session.notes,
                cpt_code=session.cpt_code,
                cpt_code_manual=session.cpt_code_manual,
                dsm_codes=session.dsm_codes,
                icd_codes=session.icd_codes,
                modifiers=session.modifiers,
                is_coded=session.is_coded,
                is_ready_for_claim=session.is_ready_for_claim,
                created_at=session.created_at.isoformat(),
                updated_at=session.updated_at.isoformat(),
            )
            for session in sessions
        ]

    except Exception as e:
        logger.error(f"Error in get_sessions_ready_for_claim: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving sessions ready for claim: {str(e)}",
        )


@router.get("/suggest-cpt/{duration}")
async def suggest_cpt_code(
    duration: int,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Suggest CPT code for session duration"""
    clinic_id = auth_context.clinic_id
    session_service = SessionService(db)
    suggested_code = session_service.suggest_cpt_code(duration)

    return {"suggested_cpt_code": suggested_code, "duration": duration}
