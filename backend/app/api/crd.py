"""
Coverage Requirements Discovery (CRD) API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Dict
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.crd_service import CRDService


router = APIRouter()


class CRDCheckRequest(BaseModel):
    """Request model for CRD check"""
    patient_id: str = Field(..., example="patient-123")
    payer_id: str = Field(..., example="test_payer")
    provider_id: str = Field(..., example="provider-1")
    service_code: str = Field(..., example="90834")
    appointment_date: Optional[str] = Field(None, example="2024-12-01T10:00:00Z")
    clinic_id: Optional[str] = None


class CRDCheckResponse(BaseModel):
    """Response model for CRD check"""
    pa_required: bool
    reason: Optional[str] = None
    card_details: Optional[Dict] = None
    
    class Config:
        from_attributes = True


@router.post("/check", summary="Check Coverage Requirements", response_model=CRDCheckResponse)
async def check_coverage_requirements(
    request: CRDCheckRequest,
    db: Session = Depends(get_db)
):
    """
    Check if prior authorization is required for a service
    
    Triggers CDS Hooks 'appointment-book' to payer's CRD endpoint.
    Falls back to static configuration if CRD service unavailable.
    """
    try:
        crd_service = CRDService(db)
        
        pa_required, reason, card_details = crd_service.check_pa_requirement(
            patient_id=request.patient_id,
            payer_id=request.payer_id,
            provider_id=request.provider_id,
            service_code=request.service_code,
            appointment_date=request.appointment_date,
            clinic_id=request.clinic_id
        )
        
        return CRDCheckResponse(
            pa_required=pa_required,
            reason=reason,
            card_details=card_details
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error checking coverage requirements: {str(e)}"
        )

