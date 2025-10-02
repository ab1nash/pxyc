"""
Claims API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session
import logging

from app.database import get_db
from app.services.claim_service import ClaimService
from app.models.database_models import ClaimStatus
from app.core.auth_core.auth_middleware import (
    get_current_auth_context,
    get_db_for_auth_context,
    AuthContext,
)

logger = logging.getLogger(__name__)

router = APIRouter()

# Request/Response models
class ClaimCreateRequest(BaseModel):
    session_id: str
    patient_id: str
    cpt_codes: List[str]
    dsm_codes: Optional[List[str]] = None
    icd_codes: Optional[List[str]] = None
    modifiers: Optional[List[str]] = None
    claim_amount: Optional[float] = None
    notes: Optional[str] = None

class ClaimUpdateRequest(BaseModel):
    cpt_codes: Optional[List[str]] = None
    dsm_codes: Optional[List[str]] = None
    icd_codes: Optional[List[str]] = None
    modifiers: Optional[List[str]] = None
    claim_amount: Optional[float] = None
    notes: Optional[str] = None

class ClaimSubmitRequest(BaseModel):
    pass  # No additional data needed for submission

class ClaimApproveRequest(BaseModel):
    approved_amount: Optional[float] = None

class ClaimDenyRequest(BaseModel):
    denial_reason: str

class ClaimAppealRequest(BaseModel):
    appeal_notes: Optional[str] = None

class ClaimResponse(BaseModel):
    id: str
    session_id: str
    patient_id: str
    claim_number: Optional[str]
    status: str
    cpt_codes: List[str]
    dsm_codes: Optional[List[str]]
    icd_codes: Optional[List[str]]
    modifiers: Optional[List[str]]
    claim_amount: Optional[float]
    approved_amount: Optional[float]
    patient_responsibility: Optional[float]
    insurance_claim_id: Optional[str]
    payer_name: Optional[str]
    submitted_date: Optional[str]
    approved_date: Optional[str]
    denied_date: Optional[str]
    denial_reason: Optional[str]
    appeal_submitted_date: Optional[str]
    appeal_resolution_date: Optional[str]
    appeal_outcome: Optional[str]
    notes: Optional[str]
    created_at: str
    updated_at: str


@router.post("/", response_model=ClaimResponse)
async def create_claim(
    claim_data: ClaimCreateRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Create a new claim"""
    try:
        clinic_id = auth_context.clinic_id
        claim_service = ClaimService(db)

        # Convert to dict
        claim_dict = claim_data.dict()

        # Validate data
        errors = claim_service.validate_claim_data(claim_dict)
        if errors:
            raise HTTPException(status_code=400, detail=f"Validation errors: {', '.join(errors)}")

        claim = claim_service.create_claim(clinic_id, claim_dict)

        return ClaimResponse(
            id=claim.id,
            session_id=claim.session_id,
            patient_id=claim.patient_id,
            claim_number=claim.claim_number,
            status=claim.status.value,
            cpt_codes=claim.cpt_codes,
            dsm_codes=claim.dsm_codes,
            icd_codes=claim.icd_codes,
            modifiers=claim.modifiers,
            claim_amount=claim.claim_amount,
            approved_amount=claim.approved_amount,
            patient_responsibility=claim.patient_responsibility,
            insurance_claim_id=claim.insurance_claim_id,
            payer_name=claim.payer_name,
            submitted_date=claim.submitted_date.isoformat() if claim.submitted_date else None,
            approved_date=claim.approved_date.isoformat() if claim.approved_date else None,
            denied_date=claim.denied_date.isoformat() if claim.denied_date else None,
            denial_reason=claim.denial_reason,
            appeal_submitted_date=claim.appeal_submitted_date.isoformat() if claim.appeal_submitted_date else None,
            appeal_resolution_date=claim.appeal_resolution_date.isoformat() if claim.appeal_resolution_date else None,
            appeal_outcome=claim.appeal_outcome,
            notes=claim.notes,
            created_at=claim.created_at.isoformat(),
            updated_at=claim.updated_at.isoformat()
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating claim: {str(e)}")


@router.post("/from-session/{session_id}")
async def create_claim_from_session(
    session_id: str,
    additional_data: Optional[ClaimCreateRequest] = None,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Create claim from session data"""
    try:
        clinic_id = auth_context.clinic_id
        claim_service = ClaimService(db)

        additional_dict = additional_data.dict() if additional_data else {}
        claim = claim_service.create_claim_from_session(session_id, clinic_id, additional_dict)

        if not claim:
            raise HTTPException(status_code=404, detail="Session not found or not ready for claim")

        return {"message": "Claim created successfully", "claim_id": claim.id}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating claim from session: {str(e)}")


@router.get("/{claim_id}", response_model=ClaimResponse)
async def get_claim(
    claim_id: str,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get claim by ID"""
    clinic_id = auth_context.clinic_id
    claim_service = ClaimService(db)
    claim = claim_service.get_claim(claim_id, clinic_id)

    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    return ClaimResponse(
        id=claim.id,
        session_id=claim.session_id,
        patient_id=claim.patient_id,
        claim_number=claim.claim_number,
        status=claim.status.value,
        cpt_codes=claim.cpt_codes,
        dsm_codes=claim.dsm_codes,
        icd_codes=claim.icd_codes,
        modifiers=claim.modifiers,
        claim_amount=claim.claim_amount,
        approved_amount=claim.approved_amount,
        patient_responsibility=claim.patient_responsibility,
        insurance_claim_id=claim.insurance_claim_id,
        payer_name=claim.payer_name,
        submitted_date=claim.submitted_date.isoformat() if claim.submitted_date else None,
        approved_date=claim.approved_date.isoformat() if claim.approved_date else None,
        denied_date=claim.denied_date.isoformat() if claim.denied_date else None,
        denial_reason=claim.denial_reason,
        appeal_submitted_date=claim.appeal_submitted_date.isoformat() if claim.appeal_submitted_date else None,
        appeal_resolution_date=claim.appeal_resolution_date.isoformat() if claim.appeal_resolution_date else None,
        appeal_outcome=claim.appeal_outcome,
        notes=claim.notes,
        created_at=claim.created_at.isoformat(),
        updated_at=claim.updated_at.isoformat()
    )


@router.get("/", response_model=List[ClaimResponse])
async def list_claims(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    patient_id: Optional[str] = None,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """List claims with optional filtering"""
    try:
        clinic_id = auth_context.clinic_id
        claim_service = ClaimService(db)

        # Convert status string to enum if provided
        status_enum = None
        if status:
            try:
                status_enum = ClaimStatus(status)
            except ValueError:
                raise HTTPException(status_code=400, detail=f"Invalid status: {status}")

        claims = claim_service.get_claims(
            clinic_id, skip, limit, status_enum, patient_id
        )

        if not claims:
            return []

        # Convert claims to response models
        return [
            ClaimResponse(
                id=claim.id,
                session_id=claim.session_id,
                patient_id=claim.patient_id,
                claim_number=claim.claim_number,
                status=claim.status.value,
                cpt_codes=claim.cpt_codes,
                dsm_codes=claim.dsm_codes,
                icd_codes=claim.icd_codes,
                modifiers=claim.modifiers,
                claim_amount=claim.claim_amount,
                approved_amount=claim.approved_amount,
                patient_responsibility=claim.patient_responsibility,
                insurance_claim_id=claim.insurance_claim_id,
                payer_name=claim.payer_name,
                submitted_date=(
                    claim.submitted_date.isoformat() if claim.submitted_date else None
                ),
                approved_date=(
                    claim.approved_date.isoformat() if claim.approved_date else None
                ),
                denied_date=(
                    claim.denied_date.isoformat() if claim.denied_date else None
                ),
                denial_reason=claim.denial_reason,
                appeal_submitted_date=(
                    claim.appeal_submitted_date.isoformat()
                    if claim.appeal_submitted_date
                    else None
                ),
                appeal_resolution_date=(
                    claim.appeal_resolution_date.isoformat()
                    if claim.appeal_resolution_date
                    else None
                ),
                appeal_outcome=claim.appeal_outcome,
                notes=claim.notes,
                created_at=claim.created_at.isoformat(),
                updated_at=claim.updated_at.isoformat(),
            )
            for claim in claims
        ]

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in list_claims: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error retrieving claims: {str(e)}"
        )


@router.put("/{claim_id}", response_model=ClaimResponse)
async def update_claim(
    claim_id: str,
    claim_data: ClaimUpdateRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Update claim information"""
    try:
        clinic_id = auth_context.clinic_id
        claim_service = ClaimService(db)

        # Convert to dict and filter out None values
        update_dict = {k: v for k, v in claim_data.dict().items() if v is not None}

        claim = claim_service.update_claim(claim_id, clinic_id, update_dict)

        if not claim:
            raise HTTPException(status_code=404, detail="Claim not found")

        return ClaimResponse(
            id=claim.id,
            session_id=claim.session_id,
            patient_id=claim.patient_id,
            claim_number=claim.claim_number,
            status=claim.status.value,
            cpt_codes=claim.cpt_codes,
            dsm_codes=claim.dsm_codes,
            icd_codes=claim.icd_codes,
            modifiers=claim.modifiers,
            claim_amount=claim.claim_amount,
            approved_amount=claim.approved_amount,
            patient_responsibility=claim.patient_responsibility,
            insurance_claim_id=claim.insurance_claim_id,
            payer_name=claim.payer_name,
            submitted_date=claim.submitted_date.isoformat() if claim.submitted_date else None,
            approved_date=claim.approved_date.isoformat() if claim.approved_date else None,
            denied_date=claim.denied_date.isoformat() if claim.denied_date else None,
            denial_reason=claim.denial_reason,
            appeal_submitted_date=claim.appeal_submitted_date.isoformat() if claim.appeal_submitted_date else None,
            appeal_resolution_date=claim.appeal_resolution_date.isoformat() if claim.appeal_resolution_date else None,
            appeal_outcome=claim.appeal_outcome,
            notes=claim.notes,
            created_at=claim.created_at.isoformat(),
            updated_at=claim.updated_at.isoformat()
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating claim: {str(e)}")


@router.post("/{claim_id}/submit")
async def submit_claim(
    claim_id: str,
    submit_data: ClaimSubmitRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Submit a claim for processing"""
    try:
        clinic_id = auth_context.clinic_id
        claim_service = ClaimService(db)
        claim = claim_service.submit_claim(claim_id, clinic_id)

        if not claim:
            raise HTTPException(status_code=404, detail="Claim not found or not in draft status")

        return {"message": "Claim submitted successfully", "claim_id": claim_id}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error submitting claim: {str(e)}")


@router.post("/{claim_id}/approve")
async def approve_claim(
    claim_id: str,
    approve_data: ClaimApproveRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Approve a claim"""
    try:
        clinic_id = auth_context.clinic_id
        claim_service = ClaimService(db)
        claim = claim_service.approve_claim(claim_id, clinic_id, approve_data.approved_amount)

        if not claim:
            raise HTTPException(status_code=404, detail="Claim not found or not in submitted status")

        return {"message": "Claim approved successfully", "claim_id": claim_id}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error approving claim: {str(e)}")


@router.post("/{claim_id}/deny")
async def deny_claim(
    claim_id: str,
    deny_data: ClaimDenyRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Deny a claim"""
    try:
        clinic_id = auth_context.clinic_id
        claim_service = ClaimService(db)
        claim = claim_service.deny_claim(claim_id, clinic_id, deny_data.denial_reason)

        if not claim:
            raise HTTPException(status_code=404, detail="Claim not found or not in submitted status")

        return {"message": "Claim denied successfully", "claim_id": claim_id}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error denying claim: {str(e)}")


@router.post("/{claim_id}/appeal")
async def submit_appeal(
    claim_id: str,
    appeal_data: ClaimAppealRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Submit an appeal for a denied claim"""
    try:
        clinic_id = auth_context.clinic_id
        claim_service = ClaimService(db)
        claim = claim_service.submit_appeal(claim_id, clinic_id, appeal_data.appeal_notes)

        if not claim:
            raise HTTPException(status_code=404, detail="Claim not found or not denied")

        return {"message": "Appeal submitted successfully", "claim_id": claim_id}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error submitting appeal: {str(e)}")


@router.get("/denied/list")
async def get_denied_claims(
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get denied claims"""
    clinic_id = auth_context.clinic_id
    claim_service = ClaimService(db)
    claims = claim_service.get_denied_claims(clinic_id)

    return [
        ClaimResponse(
            id=claim.id,
            session_id=claim.session_id,
            patient_id=claim.patient_id,
            claim_number=claim.claim_number,
            status=claim.status.value,
            cpt_codes=claim.cpt_codes,
            dsm_codes=claim.dsm_codes,
            icd_codes=claim.icd_codes,
            modifiers=claim.modifiers,
            claim_amount=claim.claim_amount,
            approved_amount=claim.approved_amount,
            patient_responsibility=claim.patient_responsibility,
            insurance_claim_id=claim.insurance_claim_id,
            payer_name=claim.payer_name,
            submitted_date=claim.submitted_date.isoformat() if claim.submitted_date else None,
            approved_date=claim.approved_date.isoformat() if claim.approved_date else None,
            denied_date=claim.denied_date.isoformat() if claim.denied_date else None,
            denial_reason=claim.denial_reason,
            appeal_submitted_date=claim.appeal_submitted_date.isoformat() if claim.appeal_submitted_date else None,
            appeal_resolution_date=claim.appeal_resolution_date.isoformat() if claim.appeal_resolution_date else None,
            appeal_outcome=claim.appeal_outcome,
            notes=claim.notes,
            created_at=claim.created_at.isoformat(),
            updated_at=claim.updated_at.isoformat()
        )
        for claim in claims
    ]


@router.get("/statistics/dashboard")
async def get_claim_statistics(
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get claim statistics for dashboard"""
    clinic_id = auth_context.clinic_id
    claim_service = ClaimService(db)
    return claim_service.get_claim_statistics(clinic_id)
