"""
Prior Authorization API Endpoints
Per CMS-0057-F requirement
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from datetime import date

from app.database import get_db
from app.services.pas_service import PASService
from app.models.prior_authorization import PriorAuthorization


router = APIRouter()


class PASubmitRequest(BaseModel):
    """Request body for PA submission"""
    patient_id: str
    appointment_id: str
    payer_id: str
    service_codes: List[str]  # CPT codes
    diagnosis_codes: List[str]  # ICD-10 codes
    questionnaire_response: Optional[dict] = None  # DTR response


class PAResponse(BaseModel):
    """PA record response"""
    id: str
    appointment_id: Optional[str] = None
    payer_id: str
    status: str
    authorization_number: Optional[str] = None
    denial_reason: Optional[str] = None
    end_date: Optional[date] = None
    
    class Config:
        from_attributes = True


@router.post("/submit", response_model=PAResponse)
def submit_prior_authorization(
    request: PASubmitRequest,
    db: Session = Depends(get_db)
):
    """
    Submit Prior Authorization request to payer
    
    Per CMS-0057-F: Automated PA submission required by 2027
    
    Workflow:
    1. Build FHIR PAS Bundle
    2. Submit to payer via $submit operation
    3. Parse ClaimResponse
    4. Return PA status
    
    Returns:
    - 200: PA submitted successfully (check status field)
    - 400: Invalid request
    - 500: Technical error
    """
    pas_service = PASService(db)
    
    pa, error = pas_service.submit_pa_request(
        patient_id=request.patient_id,
        appointment_id=request.appointment_id,
        payer_id=request.payer_id,
        service_codes=request.service_codes,
        diagnosis_codes=request.diagnosis_codes,
        questionnaire_response=request.questionnaire_response
    )
    
    if not pa:
        raise HTTPException(status_code=500, detail=error or "Failed to create PA request")
    
    return pa


@router.get("/{pa_id}/status", response_model=PAResponse)
def check_pa_status(
    pa_id: str,
    db: Session = Depends(get_db)
):
    """
    Check status of existing PA
    
    For pended PAs, queries payer using $inquire operation
    
    Returns:
    - 200: Current PA status
    - 404: PA not found
    """
    pas_service = PASService(db)
    pa, error = pas_service.check_pa_status(pa_id)
    
    if not pa:
        raise HTTPException(status_code=404, detail="PA not found")
    
    if error:
        raise HTTPException(status_code=500, detail=error)
    
    return pa


@router.get("/appointment/{appointment_id}", response_model=List[PAResponse])
def get_appointment_pas(
    appointment_id: str,
    db: Session = Depends(get_db)
):
    """
    Get all PAs for an appointment
    
    Returns:
    - 200: List of PAs (may be empty)
    """
    pas = db.query(PriorAuthorization).filter(
        PriorAuthorization.appointment_id == appointment_id
    ).all()
    
    return pas

