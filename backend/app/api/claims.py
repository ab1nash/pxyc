"""
Claims API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import Response
from typing import List, Optional, Dict, Any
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
# New imports for orchestrator-based claim generation
from app.models.canonical_claim import ServiceContextObject
from app.core.medical_coding.orchestrator import MedicalCodeOrchestrator
from app.payer_integration.cms1500_pdf_adapter import CMS1500PDFAdapter
from app.services.claim_persistence_service import ClaimPersistenceService

logger = logging.getLogger(__name__)

router = APIRouter()

# Request/Response models
class ClaimCreateRequest(BaseModel):
    session_id: str
    patient_id: str
    cpt_codes: List  # Can be List[str] or List[dict]
    dsm_codes: Optional[List] = None  # Can be List[str] or List[dict]
    icd_codes: Optional[List] = None  # Can be List[str] or List[dict]
    modifiers: Optional[List[str]] = None
    claim_amount: Optional[float] = None
    notes: Optional[str] = None

class ClaimUpdateRequest(BaseModel):
    cpt_codes: Optional[List] = None  # Can be List[str] or List[dict]
    dsm_codes: Optional[List] = None  # Can be List[str] or List[dict]
    icd_codes: Optional[List] = None  # Can be List[str] or List[dict]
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
    patient_name: Optional[str] = None
    session_date: Optional[str] = None
    claim_number: Optional[str]
    status: str
    cpt_codes: List  # Can be List[str] or List[dict] for backward compatibility
    dsm_codes: Optional[List] = (
        None  # Can be List[str] or List[dict] for backward compatibility
    )
    icd_codes: Optional[List] = (
        None  # Can be List[str] or List[dict] for backward compatibility
    )
    modifiers: Optional[List[str]] = None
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

        # Get patient names and session dates for all claims using common utilities
        from app.utils.entity_mappers import (
            batch_fetch_patients,
            batch_fetch_sessions,
            format_session_date,
        )

        patient_ids = [claim.patient_id for claim in claims]
        session_ids = [claim.session_id for claim in claims]

        patient_map = batch_fetch_patients(db, patient_ids, clinic_id)
        session_map = batch_fetch_sessions(db, session_ids, clinic_id)

        # Convert claims to response models
        return [
            ClaimResponse(
                id=claim.id,
                session_id=claim.session_id,
                patient_id=claim.patient_id,
                patient_name=patient_map.get(claim.patient_id, "Unknown Patient"),
                session_date=format_session_date(session_map.get(claim.session_id)),
                claim_number=claim.claim_number,
                status=claim.status.value,
                cpt_codes=claim.cpt_codes or [],
                dsm_codes=claim.dsm_codes or [],
                icd_codes=claim.icd_codes or [],
                modifiers=claim.modifiers or [],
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


@router.delete("/{claim_id}")
async def delete_claim(
    claim_id: str,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Delete a claim"""
    try:
        clinic_id = auth_context.clinic_id
        claim_service = ClaimService(db)

        success = claim_service.delete_claim(claim_id, clinic_id)

        if not success:
            raise HTTPException(status_code=404, detail="Claim not found")

        return {"message": "Claim deleted successfully", "claim_id": claim_id}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting claim: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error deleting claim: {str(e)}")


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


# =============================================================================
# New Orchestrator-Based Claim Generation Endpoints
# =============================================================================


class GenerateClaimRequest(BaseModel):
    """Request model for orchestrator-based claim generation"""

    encounter_id: str  # Primary Session/Appointment ID
    patient_id: str
    rendering_provider_id: str
    billing_provider_id: str
    referring_provider_id: Optional[str] = None
    prior_authorization_number: Optional[str] = None
    session_ids: Optional[List[str]] = None  # Multiple sessions to include in claim
    is_emergency: bool = False
    notes: Optional[str] = None


@router.post("/generate")
async def generate_claim_with_orchestrator(
    request: GenerateClaimRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """
    Generate a claim using the Medical Code Orchestrator

    This endpoint orchestrates the complete claim generation workflow:
    1. Aggregates data from patient, insurance, appointment, and clinical records
    2. Runs Medical Code Orchestrator to code diagnoses, procedures, and providers
    3. Generates CMS-1500 PDF using the canonical claim model
    4. Persists claim to database
    5. Returns claim ID and PDF download link
    """
    try:
        clinic_id = auth_context.clinic_id

        logger.info(f"Generating claim for encounter {request.encounter_id}")

        # Step 1: Aggregate data into ServiceContextObject
        # In production, query database for patient, insurance, appointment, clinical data
        service_context = _build_service_context(request, clinic_id, db)

        # Step 2: Run Medical Code Orchestrator
        orchestrator = MedicalCodeOrchestrator(clinic_id)
        canonical_claim = orchestrator.process(service_context)

        logger.info(f"Claim coded successfully: {canonical_claim.claim_id}")

        # Step 3: Generate CMS-1500 PDF
        pdf_adapter = CMS1500PDFAdapter(
            template_path=None
        )  # Template path from config in production
        pdf_bytes = pdf_adapter.generate(canonical_claim)

        # Step 4: Persist claim
        persistence_service = ClaimPersistenceService(clinic_id, db)
        claim_id = persistence_service.save_claim(
            canonical_claim,
            pdf_file_path=f"/claims/{canonical_claim.claim_id}.pdf",  # Would be actual storage path
        )

        logger.info(f"Claim persisted: {claim_id}")

        # Step 5: Return response
        return {
            "success": True,
            "claim_id": claim_id,
            "status": canonical_claim.status,
            "total_charges": canonical_claim.claim_totals.total_charges,
            "service_line_count": len(canonical_claim.service_lines),
            "diagnosis_count": len(canonical_claim.diagnoses),
            "validation_errors": canonical_claim.validation_errors,
            "validation_warnings": canonical_claim.validation_warnings,
            "pdf_download_url": f"/api/claims/{claim_id}/pdf",
        }

    except ValueError as ve:
        logger.error(f"Validation error: {str(ve)}")
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.error(f"Error generating claim: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating claim: {str(e)}")


@router.get("/{claim_id}/pdf")
async def download_claim_pdf(
    claim_id: str,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """
    Download CMS-1500 PDF for a claim

    Returns the generated PDF file as downloadable content
    """
    try:
        clinic_id = auth_context.clinic_id

        # Retrieve claim
        persistence_service = ClaimPersistenceService(clinic_id, db)
        canonical_claim = persistence_service.get_claim(claim_id)

        if not canonical_claim:
            raise HTTPException(status_code=404, detail="Claim not found")

        # Regenerate PDF (in production, retrieve from storage)
        pdf_adapter = CMS1500PDFAdapter(template_path=None)
        pdf_bytes = pdf_adapter.generate(canonical_claim)

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=CMS1500_{claim_id}.pdf"
            },
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading PDF: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error downloading PDF: {str(e)}")


@router.get("/{claim_id}/canonical")
async def get_canonical_claim(
    claim_id: str,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """
    Get the canonical claim model in JSON format

    Useful for debugging and reprocessing claims
    """
    try:
        clinic_id = auth_context.clinic_id

        persistence_service = ClaimPersistenceService(clinic_id, db)
        canonical_claim = persistence_service.get_claim(claim_id)

        if not canonical_claim:
            raise HTTPException(status_code=404, detail="Claim not found")

        return canonical_claim.dict()

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving canonical claim: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving claim: {str(e)}")


# Helper function to build ServiceContextObject
def _build_service_context(
    request: GenerateClaimRequest, clinic_id: str, db: Session
) -> ServiceContextObject:
    """
    Build ServiceContextObject from request and database data

    Queries:
    - Patient demographics and insurance
    - Session/appointment details
    - Clinical diagnoses from encounter notes
    """
    from app.models.database_models import Patient, Session as SessionModel

    # Query patient data
    patient = (
        db.query(Patient)
        .filter(Patient.id == request.patient_id, Patient.clinic_id == clinic_id)
        .first()
    )

    if not patient:
        raise ValueError(f"Patient {request.patient_id} not found")

    # Query primary session
    session = (
        db.query(SessionModel)
        .filter(
            SessionModel.id == request.encounter_id, SessionModel.clinic_id == clinic_id
        )
        .first()
    )

    if not session:
        raise ValueError(f"Session {request.encounter_id} not found")

    # Get all sessions if multiple session_ids provided
    sessions_to_bill = [session]
    if request.session_ids and len(request.session_ids) > 1:
        additional_sessions = (
            db.query(SessionModel)
            .filter(
                SessionModel.id.in_(
                    [sid for sid in request.session_ids if sid != request.encounter_id]
                ),
                SessionModel.clinic_id == clinic_id,
                SessionModel.patient_id == request.patient_id,
            )
            .all()
        )
        sessions_to_bill.extend(additional_sessions)

    # Build patient demographics
    patient_demographics = {
        "first_name": patient.first_name,
        "last_name": patient.last_name,
        "middle_initial": "",  # Not stored in current model
        "date_of_birth": patient.date_of_birth,
        "gender": patient.gender,
        "address": patient.address or "",
        "city": patient.city or "",
        "state": patient.state,
        "zip_code": patient.zip_code or "",
        "phone": patient.phone or "",
    }

    # Build insurance info
    # Get insurance type from patient, handling enum values
    insurance_type = getattr(patient, "insurance_type", None)
    if insurance_type:
        # If it's an enum, get its value; otherwise use as string
        payer_type = (
            insurance_type.value
            if hasattr(insurance_type, "value")
            else str(insurance_type)
        )
    else:
        # Default to GROUP_HEALTH_PLAN (commercial insurance)
        payer_type = "GROUP_HEALTH_PLAN"

    insurance_info = {
        "insurance_name": patient.insurance_name,
        "subscriber_id": patient.subscriber_id,
        "group_number": patient.group_number or "",
        "policy_number": patient.policy_number,
        "relationship_to_subscriber": patient.relationship_to_subscriber,
        "payer_type": payer_type,
        "payer_address": "",  # Would come from payer config
        "insured_name": getattr(patient, "insured_name", None)
        or patient.first_name + " " + patient.last_name,
        "insured_dob": getattr(patient, "insured_dob", None) or patient.date_of_birth,
        "insured_sex": getattr(patient, "insured_sex", None) or patient.gender,
    }

    # Build appointment details from primary session
    appointment_details = {
        "date": (
            str(session.session_date.date()) if session.session_date else "2024-01-01"
        ),
        "duration": session.duration or 45,
        "modality": session.service_type
        or "In-Person",  # Telehealth detection could be enhanced
        "patient_location": "Office",  # Would need location data
        "location_id": clinic_id,
        "cpt_code": session.cpt_code,
        "is_telehealth": getattr(session, "is_telehealth", False),
    }

    # Build additional session details if multiple sessions
    additional_sessions = None
    if len(sessions_to_bill) > 1:
        additional_sessions = []
        for s in sessions_to_bill[1:]:  # Skip the first (primary) session
            additional_sessions.append(
                {
                    "date": (
                        str(s.session_date.date()) if s.session_date else "2024-01-01"
                    ),
                    "duration": s.duration or 45,
                    "modality": s.service_type or "In-Person",
                    "patient_location": "Office",
                    "location_id": clinic_id,
                    "cpt_code": s.cpt_code,
                    "is_telehealth": getattr(s, "is_telehealth", False),
                }
            )

    # Extract clinical diagnoses from all sessions
    clinical_diagnoses = []
    for s in sessions_to_bill:
        if s.diagnosis:
            # Clean up diagnosis text
            diag_text = s.diagnosis.strip()
            if diag_text and diag_text not in clinical_diagnoses:
                clinical_diagnoses.append(diag_text)

    if not clinical_diagnoses:
        clinical_diagnoses = ["Unspecified disorder"]

    service_context = ServiceContextObject(
        patient_id=request.patient_id,
        clinic_id=clinic_id,
        encounter_id=request.encounter_id,
        patient_demographics=patient_demographics,
        insurance_info=insurance_info,
        secondary_insurance_info=None,
        appointment_details=appointment_details,
        additional_sessions=additional_sessions,
        clinical_diagnoses=clinical_diagnoses,
        service_type=session.service_type or "Individual Psychotherapy",
        rendering_provider_id=request.rendering_provider_id,
        billing_provider_id=request.billing_provider_id,
        referring_provider_id=request.referring_provider_id,
        prior_authorization_number=request.prior_authorization_number,
        is_emergency=request.is_emergency,
        notes=request.notes or f"Claim for {len(sessions_to_bill)} session(s)",
    )

    return service_context
