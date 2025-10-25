"""
Patient Access API - Epic 4.1
REST API for patients to access their prior authorization history
"""
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.services.patient_access_service import PatientAccessService
from app.fhir.auth.patient_auth import verify_patient_token, PatientAuthError


router = APIRouter(prefix="/api/v1/patient-access", tags=["Patient Access"])


def get_current_patient(authorization: Optional[str] = Header(None)) -> str:
    """
    Extract and validate patient from authorization header
    
    Args:
        authorization: Bearer token from Authorization header
        
    Returns:
        Patient ID
        
    Raises:
        HTTPException: If authentication fails
    """
    if not authorization:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    # Extract token from "Bearer {token}"
    token = authorization.replace("Bearer ", "")
    
    try:
        patient_id = verify_patient_token(token)
        return patient_id
    except PatientAuthError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.get("/prior-authorizations")
def get_patient_prior_authorizations(
    patient_id: str = Depends(get_current_patient),
    db: Session = Depends(get_db)
):
    """
    Get all prior authorizations for authenticated patient
    
    Returns FHIR Bundle of ClaimResponse resources per CMS Patient Access API requirement
    
    Args:
        patient_id: Extracted from authentication token
        db: Database session
        
    Returns:
        FHIR Bundle containing ClaimResponse resources
        
    Example:
        GET /api/v1/patient-access/prior-authorizations
        Authorization: Bearer patient-123
        
        Response: {
            "resourceType": "Bundle",
            "type": "collection",
            "entry": [
                {
                    "resource": {
                        "resourceType": "ClaimResponse",
                        "status": "active",
                        "preAuthRef": "AUTH-2025-001"
                    }
                }
            ]
        }
    """
    service = PatientAccessService(db)
    
    try:
        bundle = service.get_patient_pa_history(patient_id)
        return bundle
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving PA history: {str(e)}")


@router.get("/prior-authorizations/{pa_id}")
def get_specific_prior_authorization(
    pa_id: str,
    patient_id: str = Depends(get_current_patient),
    db: Session = Depends(get_db)
):
    """
    Get specific prior authorization by ID
    
    Args:
        pa_id: Prior authorization identifier
        patient_id: Extracted from authentication token
        db: Database session
        
    Returns:
        FHIR ClaimResponse resource
        
    Example:
        GET /api/v1/patient-access/prior-authorizations/pa-123
        Authorization: Bearer patient-123
    """
    service = PatientAccessService(db)
    
    try:
        claim_response = service.get_pa_by_id(patient_id, pa_id)
        return claim_response
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving PA: {str(e)}")

