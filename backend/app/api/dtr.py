"""
Documentation Templates & Rules (DTR) API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.dtr_service import DTRService


router = APIRouter()


class DTRQuestionnaireRequest(BaseModel):
    """Request model for fetching questionnaire"""
    payer_id: str = Field(..., example="test_payer")
    service_code: str = Field(..., example="90834")


class DTRPrepopulateRequest(BaseModel):
    """Request model for prepopulating questionnaire"""
    payer_id: str = Field(..., example="test_payer")
    service_code: str = Field(..., example="90834")
    patient_id: str = Field(..., example="patient-123")
    session_id: Optional[str] = Field(None, example="session-456")
    clinic_id: Optional[str] = None


class DTRQuestionnaireResponse(BaseModel):
    """Response model for questionnaire"""
    questionnaire: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class DTRResponseData(BaseModel):
    """Response model for prepopulated questionnaire response"""
    questionnaire_response: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


@router.post("/questionnaire", summary="Fetch DTR Questionnaire", response_model=DTRQuestionnaireResponse)
async def fetch_questionnaire(
    request: DTRQuestionnaireRequest,
    db: Session = Depends(get_db)
):
    """
    Fetch FHIR Questionnaire from payer DTR endpoint
    
    Returns the payer's questionnaire for the specified service code.
    """
    try:
        dtr_service = DTRService(db)
        
        questionnaire, error = dtr_service.fetch_questionnaire(
            payer_id=request.payer_id,
            service_code=request.service_code
        )
        
        if error:
            return DTRQuestionnaireResponse(questionnaire=None, error=error)
        
        # Convert to dict for JSON response
        questionnaire_dict = questionnaire.dict() if questionnaire else None
        
        return DTRQuestionnaireResponse(
            questionnaire=questionnaire_dict,
            error=None
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching questionnaire: {str(e)}"
        )


@router.post("/prepopulate", summary="Prepopulate Questionnaire Response", response_model=DTRResponseData)
async def prepopulate_questionnaire_response(
    request: DTRPrepopulateRequest,
    db: Session = Depends(get_db)
):
    """
    Fetch questionnaire and prepopulate with patient/clinical data
    
    Returns a QuestionnaireResponse with pre-filled demographic and clinical data.
    Provider can review/edit before submitting with PA request.
    """
    try:
        dtr_service = DTRService(db)
        
        # First fetch the questionnaire
        questionnaire, error = dtr_service.fetch_questionnaire(
            payer_id=request.payer_id,
            service_code=request.service_code
        )
        
        if error or not questionnaire:
            return DTRResponseData(
                questionnaire_response=None,
                error=error or "No questionnaire found"
            )
        
        # Prepopulate with patient/session data
        qr, error = dtr_service.prepopulate_questionnaire_response(
            questionnaire=questionnaire,
            patient_id=request.patient_id,
            session_id=request.session_id,
            clinic_id=request.clinic_id
        )
        
        if error:
            return DTRResponseData(questionnaire_response=None, error=error)
        
        # Convert to dict for JSON response
        qr_dict = qr.dict() if qr else None
        
        return DTRResponseData(
            questionnaire_response=qr_dict,
            error=None
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error prepopulating questionnaire: {str(e)}"
        )

