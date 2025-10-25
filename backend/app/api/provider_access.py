"""
Provider Access API - Epic 4.2
REST API for in-network providers to access patient data
"""
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.services.provider_access_service import ProviderAccessService
from app.fhir.auth.provider_auth import verify_provider_token, ProviderAuthError


router = APIRouter(prefix="/api/v1/provider-access", tags=["Provider Access"])


def get_current_provider(authorization: Optional[str] = Header(None)) -> str:
    """
    Extract and validate provider from authorization header
    
    Args:
        authorization: Bearer token from Authorization header
        
    Returns:
        Provider ID
        
    Raises:
        HTTPException: If authentication fails
    """
    if not authorization:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    # Extract token from "Bearer {token}"
    token = authorization.replace("Bearer ", "")
    
    try:
        provider_id = verify_provider_token(token)
        return provider_id
    except ProviderAuthError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.get("/patient/{patient_id}")
def get_patient_uscdi_data(
    patient_id: str,
    provider_id: str = Depends(get_current_provider),
    db: Session = Depends(get_db)
):
    """
    Get USCDI v3 data for a patient
    
    Requires provider authentication and attribution.
    Returns empty bundle if patient opted out.
    
    Args:
        patient_id: Patient identifier
        provider_id: Extracted from authentication token
        db: Database session
        
    Returns:
        FHIR Bundle containing Patient, Condition, ClaimResponse resources
        
    Example:
        GET /api/v1/provider-access/patient/patient-123
        Authorization: Bearer provider-1
        
        Response: {
            "resourceType": "Bundle",
            "type": "collection",
            "entry": [
                {
                    "resource": {
                        "resourceType": "Patient",
                        "id": "patient-123",
                        "name": [{"family": "Doe", "given": ["John"]}]
                    }
                }
            ]
        }
    """
    service = ProviderAccessService(db)
    
    try:
        bundle = service.get_patient_data(provider_id, patient_id)
        return bundle
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving patient data: {str(e)}")


@router.get("/attribution/{patient_id}")
def check_provider_attribution(
    patient_id: str,
    provider_id: str = Depends(get_current_provider),
    db: Session = Depends(get_db)
):
    """
    Check if provider has attribution to access patient data
    
    Args:
        patient_id: Patient identifier
        provider_id: Extracted from authentication token
        db: Database session
        
    Returns:
        Attribution status
        
    Example:
        GET /api/v1/provider-access/attribution/patient-123
        Authorization: Bearer provider-1
        
        Response: {
            "has_attribution": true,
            "attribution_type": "direct_care"
        }
    """
    service = ProviderAccessService(db)
    
    has_direct_attribution = service.check_provider_attribution(provider_id, patient_id)
    
    if has_direct_attribution:
        return {
            "has_attribution": True,
            "attribution_type": "direct_care",
            "provider_id": provider_id,
            "patient_id": patient_id
        }
    
    # Check organization attribution
    patient = db.query(service.db.query(Patient).filter(Patient.id == patient_id).first())
    if patient:
        has_org_attribution = service.check_organization_attribution(
            provider_id, patient_id, patient.clinic_id
        )
        
        if has_org_attribution:
            return {
                "has_attribution": True,
                "attribution_type": "organization",
                "provider_id": provider_id,
                "patient_id": patient_id
            }
    
    return {
        "has_attribution": False,
        "provider_id": provider_id,
        "patient_id": patient_id
    }

