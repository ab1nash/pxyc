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
from app.models.database_models import ServiceType
from app.core.data_core.safe_data_service import SafeDataService
from app.core.data_core.response_wrapper import APIResponse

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
    dsm_codes: Optional[List[str]] = None
    icd_codes: Optional[List[str]] = None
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
    dsm_codes: Optional[List[str]]
    icd_codes: Optional[List[str]]
    modifiers: Optional[List[str]]
    is_coded: bool
    is_ready_for_claim: bool
    created_at: str
    updated_at: str

@router.post("/", response_model=SessionResponse)
async def create_session(session_data: SessionCreateRequest, clinic_id: str = "default_clinic", db: Session = Depends(get_db)):
    """Create a new session"""
    try:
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
            service_type=session.service_type.value,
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
            updated_at=session.updated_at.isoformat()
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating session: {str(e)}")

@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str, clinic_id: str = "default_clinic", db: Session = Depends(get_db)):
    """Get session by ID"""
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
        service_type=session.service_type.value,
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
        updated_at=session.updated_at.isoformat()
    )


@router.get("/", response_model=APIResponse)
async def list_sessions(
    clinic_id: str = "default_clinic",
    skip: int = 0,
    limit: int = 100,
    patient_id: Optional[str] = None,
    doctor_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List sessions with optional filtering - with graceful error handling"""
    try:
        session_service = SessionService(db)
        sessions = session_service.get_sessions(
            clinic_id, skip, limit, patient_id, doctor_id
        )

        if not sessions:
            return APIResponse.success_response(
                data=[],
                metadata={
                    "total_count": 0,
                    "clinic_id": clinic_id,
                    "filters": {
                        "patient_id": patient_id,
                        "doctor_id": doctor_id,
                        "skip": skip,
                        "limit": limit,
                    },
                },
            )

        # Convert sessions to dictionaries for safe processing
        session_dicts = []
        for session in sessions:
            session_dict = {
                "id": session.id,
                "patient_id": session.patient_id,
                "doctor_id": session.doctor_id,
                "session_date": session.session_date,
                "duration": session.duration,
                "service_type": session.service_type.value,
                "is_telehealth": session.is_telehealth,
                "assessment": session.assessment,
                "diagnosis": session.diagnosis,
                "treatment_plan": session.treatment_plan,
                "notes": session.notes,
                "cpt_code": session.cpt_code,
                "cpt_code_manual": session.cpt_code_manual,
                "dsm_codes": session.dsm_codes,
                "icd_codes": session.icd_codes,
                "modifiers": session.modifiers,
                "is_coded": session.is_coded,
                "is_ready_for_claim": session.is_ready_for_claim,
                "created_at": session.created_at,
                "updated_at": session.updated_at,
            }
            session_dicts.append(session_dict)

        # Use safe data service to handle potential data corruption
        safe_data_service = SafeDataService(db)
        successful_models, errors = safe_data_service.safe_create_response_models(
            SessionResponse, session_dicts, "list_sessions"
        )

        # Log data quality issues
        safe_data_service.log_data_quality_issues(errors, "list_sessions")

        # Create response
        if errors and not successful_models:
            # Complete failure
            return APIResponse.error_response(
                errors=[],
                metadata={
                    "total_count": len(sessions),
                    "successful_count": 0,
                    "failed_count": len(errors),
                    "clinic_id": clinic_id,
                    "filters": {
                        "patient_id": patient_id,
                        "doctor_id": doctor_id,
                        "skip": skip,
                        "limit": limit,
                    },
                },
            )
        elif errors:
            # Partial success
            return safe_data_service.create_partial_success_response(
                successful_models, errors, "list_sessions"
            )
        else:
            # Complete success
            return APIResponse.success_response(
                data=successful_models,
                metadata={
                    "total_count": len(successful_models),
                    "successful_count": len(successful_models),
                    "failed_count": 0,
                    "clinic_id": clinic_id,
                    "filters": {
                        "patient_id": patient_id,
                        "doctor_id": doctor_id,
                        "skip": skip,
                        "limit": limit,
                    },
                },
            )

    except Exception as e:
        import traceback

        error_traceback = traceback.format_exc()
        logger.error(f"Unexpected error in list_sessions: {e}\n{error_traceback}")
        return APIResponse.error_response(
            errors=[],
            metadata={
                "error": "Internal server error",
                "clinic_id": clinic_id,
                "error_details": str(e),
                "traceback": error_traceback.split("\n")[-5:],  # Last 5 lines
            },
        )

@router.put("/{session_id}", response_model=SessionResponse)
async def update_session(
    session_id: str, 
    session_data: SessionUpdateRequest, 
    clinic_id: str = "default_clinic",
    db: Session = Depends(get_db)
):
    """Update session information"""
    try:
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
            service_type=session.service_type.value,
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
            updated_at=session.updated_at.isoformat()
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating session: {str(e)}")

@router.post("/{session_id}/code")
async def code_session(
    session_id: str,
    coding_data: SessionCodingRequest,
    clinic_id: str = "default_clinic",
    db: Session = Depends(get_db)
):
    """Code a session with medical codes"""
    try:
        session_service = SessionService(db)

        coding_dict = coding_data.dict()
        session = session_service.code_session(session_id, clinic_id, coding_dict)

        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        return {"message": "Session coded successfully", "session_id": session_id}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error coding session: {str(e)}")


@router.get("/uncoded/list", response_model=APIResponse)
async def get_uncoded_sessions(clinic_id: str = "default_clinic", db: Session = Depends(get_db)):
    """Get sessions that need coding - with graceful error handling"""
    try:
        session_service = SessionService(db)
        sessions = session_service.get_uncoded_sessions(clinic_id)

        if not sessions:
            return APIResponse.success_response(
                data=[],
                metadata={
                    "total_count": 0,
                    "clinic_id": clinic_id,
                    "filter": "uncoded",
                },
            )

        # Convert sessions to dictionaries for safe processing
        session_dicts = []
        for session in sessions:
            session_dict = {
                "id": session.id,
                "patient_id": session.patient_id,
                "doctor_id": session.doctor_id,
                "session_date": session.session_date,
                "duration": session.duration,
                "service_type": session.service_type.value,
                "is_telehealth": session.is_telehealth,
                "assessment": session.assessment,
                "diagnosis": session.diagnosis,
                "treatment_plan": session.treatment_plan,
                "notes": session.notes,
                "cpt_code": session.cpt_code,
                "cpt_code_manual": session.cpt_code_manual,
                "dsm_codes": session.dsm_codes,
                "icd_codes": session.icd_codes,
                "modifiers": session.modifiers,
                "is_coded": session.is_coded,
                "is_ready_for_claim": session.is_ready_for_claim,
                "created_at": session.created_at,
                "updated_at": session.updated_at,
            }
            session_dicts.append(session_dict)

        # Use safe data service to handle potential data corruption
        safe_data_service = SafeDataService(db)
        successful_models, errors = safe_data_service.safe_create_response_models(
            SessionResponse, session_dicts, "get_uncoded_sessions"
        )

        # Log data quality issues
        safe_data_service.log_data_quality_issues(errors, "get_uncoded_sessions")

        # Create response
        if errors and not successful_models:
            # Complete failure
            return APIResponse.error_response(
                errors=[],
                metadata={
                    "total_count": len(sessions),
                    "successful_count": 0,
                    "failed_count": len(errors),
                    "clinic_id": clinic_id,
                    "filter": "uncoded",
                },
            )
        elif errors:
            # Partial success
            return safe_data_service.create_partial_success_response(
                successful_models, errors, "get_uncoded_sessions"
            )
        else:
            # Complete success
            return APIResponse.success_response(
                data=successful_models,
                metadata={
                    "total_count": len(successful_models),
                    "successful_count": len(successful_models),
                    "failed_count": 0,
                    "clinic_id": clinic_id,
                    "filter": "uncoded",
                },
            )

    except Exception as e:
        import traceback

        error_traceback = traceback.format_exc()
        logger.error(
            f"Unexpected error in get_uncoded_sessions: {e}\n{error_traceback}"
        )
        return APIResponse.error_response(
            errors=[],
            metadata={
                "error": "Internal server error",
                "clinic_id": clinic_id,
                "error_details": str(e),
                "traceback": error_traceback.split("\n")[-5:],  # Last 5 lines
            },
        )


@router.get("/ready-for-claim/list", response_model=APIResponse)
async def get_sessions_ready_for_claim(clinic_id: str = "default_clinic", db: Session = Depends(get_db)):
    """Get sessions ready for claim generation - with graceful error handling"""
    try:
        session_service = SessionService(db)
        sessions = session_service.get_sessions_ready_for_claim(clinic_id)

        if not sessions:
            return APIResponse.success_response(
                data=[],
                metadata={
                    "total_count": 0,
                    "clinic_id": clinic_id,
                    "filter": "ready_for_claim",
                },
            )

        # Convert sessions to dictionaries for safe processing
        session_dicts = []
        for session in sessions:
            session_dict = {
                "id": session.id,
                "patient_id": session.patient_id,
                "doctor_id": session.doctor_id,
                "session_date": session.session_date,
                "duration": session.duration,
                "service_type": session.service_type.value,
                "is_telehealth": session.is_telehealth,
                "assessment": session.assessment,
                "diagnosis": session.diagnosis,
                "treatment_plan": session.treatment_plan,
                "notes": session.notes,
                "cpt_code": session.cpt_code,
                "cpt_code_manual": session.cpt_code_manual,
                "dsm_codes": session.dsm_codes,
                "icd_codes": session.icd_codes,
                "modifiers": session.modifiers,
                "is_coded": session.is_coded,
                "is_ready_for_claim": session.is_ready_for_claim,
                "created_at": session.created_at,
                "updated_at": session.updated_at,
            }
            session_dicts.append(session_dict)

        # Use safe data service to handle potential data corruption
        safe_data_service = SafeDataService(db)
        successful_models, errors = safe_data_service.safe_create_response_models(
            SessionResponse, session_dicts, "get_sessions_ready_for_claim"
        )

        # Log data quality issues
        safe_data_service.log_data_quality_issues(
            errors, "get_sessions_ready_for_claim"
        )

        # Create response
        if errors and not successful_models:
            # Complete failure
            return APIResponse.error_response(
                errors=[],
                metadata={
                    "total_count": len(sessions),
                    "successful_count": 0,
                    "failed_count": len(errors),
                    "clinic_id": clinic_id,
                    "filter": "ready_for_claim",
                },
            )
        elif errors:
            # Partial success
            return safe_data_service.create_partial_success_response(
                successful_models, errors, "get_sessions_ready_for_claim"
            )
        else:
            # Complete success
            return APIResponse.success_response(
                data=successful_models,
                metadata={
                    "total_count": len(successful_models),
                    "successful_count": len(successful_models),
                    "failed_count": 0,
                    "clinic_id": clinic_id,
                    "filter": "ready_for_claim",
                },
            )

    except Exception as e:
        import traceback

        error_traceback = traceback.format_exc()
        logger.error(
            f"Unexpected error in get_sessions_ready_for_claim: {e}\n{error_traceback}"
        )
        return APIResponse.error_response(
            errors=[],
            metadata={
                "error": "Internal server error",
                "clinic_id": clinic_id,
                "error_details": str(e),
                "traceback": error_traceback.split("\n")[-5:],  # Last 5 lines
            },
        )

@router.get("/suggest-cpt/{duration}")
async def suggest_cpt_code(duration: int, clinic_id: str = "default_clinic", db: Session = Depends(get_db)):
    """Suggest CPT code for session duration"""
    session_service = SessionService(db)
    suggested_code = session_service.suggest_cpt_code(duration)
    
    return {"suggested_cpt_code": suggested_code, "duration": duration}
