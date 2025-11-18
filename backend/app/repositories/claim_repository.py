"""
Claim repository with specialized operations
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from datetime import datetime

from .base_repository import BaseRepository
from app.models.database_models import Claim, ClaimStatus


class ClaimRepository(BaseRepository[Claim]):
    """Claim repository with specialized operations"""

    def __init__(self, db: Session):
        super().__init__(db, Claim)

    def get_claims_by_status(
        self, 
        clinic_id: str, 
        status: ClaimStatus,
        skip: int = 0,
        limit: int = 100
    ) -> List[Claim]:
        """Get claims by status"""
        return self.db.query(Claim).filter(
            and_(
                Claim.clinic_id == clinic_id,
                Claim.status == status
            )
        ).order_by(desc(Claim.created_at)).offset(skip).limit(limit).all()

    def get_claims_by_patient(
        self, 
        patient_id: str, 
        clinic_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[Claim]:
        """Get claims for a specific patient"""
        return self.db.query(Claim).filter(
            and_(
                Claim.patient_id == patient_id,
                Claim.clinic_id == clinic_id
            )
        ).order_by(desc(Claim.created_at)).offset(skip).limit(limit).all()

    def get_denied_claims(self, clinic_id: str) -> List[Claim]:
        """Get denied claims"""
        return self.get_claims_by_status(clinic_id, ClaimStatus.DENIED)

    def get_pending_claims(self, clinic_id: str) -> List[Claim]:
        """Get pending claims"""
        return self.get_claims_by_status(clinic_id, ClaimStatus.SUBMITTED)

    def get_approved_claims(self, clinic_id: str) -> List[Claim]:
        """Get approved claims"""
        return self.get_claims_by_status(clinic_id, ClaimStatus.APPROVED)

    def create_claim_from_session(
        self, 
        session_id: str, 
        clinic_id: str, 
        claim_data: Dict[str, Any]
    ) -> Optional[Claim]:
        """Create claim from session data"""
        import json

        # Get session details
        from app.repositories.session_repository import SessionRepository
        session_repo = SessionRepository(self.db)
        session = session_repo.get(session_id, clinic_id)

        if not session or not session.is_ready_for_claim:
            return None

        # Try to extract codes from composite notes if available
        cpt_codes = []
        dsm_codes = session.dsm_codes or []
        icd_codes = session.icd_codes or []

        # Check if notes contain composite data with codes
        if session.notes:
            try:
                parsed_notes = json.loads(session.notes)
                if isinstance(parsed_notes, dict) and "composite_note" in parsed_notes:
                    composite = parsed_notes.get("composite_note", {})
                    # Use codes from composite note if available
                    if composite.get("cpt_codes"):
                        cpt_codes = composite.get("cpt_codes")
                    if composite.get("dsm_codes"):
                        dsm_codes = composite.get("dsm_codes")
                    if composite.get("icd_codes"):
                        icd_codes = composite.get("icd_codes")
            except (json.JSONDecodeError, AttributeError):
                # Not JSON or invalid format, use session fields
                pass

        # Fallback to single cpt_code field if no composite codes found
        if not cpt_codes and session.cpt_code:
            cpt_codes = [session.cpt_code]

        # Create claim
        claim_data.update(
            {
                "session_id": session_id,
                "patient_id": session.patient_id,
                "clinic_id": clinic_id,
                "cpt_codes": cpt_codes,
                "dsm_codes": dsm_codes,
                "icd_codes": icd_codes,
                "modifiers": session.modifiers or [],
                "status": ClaimStatus.DRAFT,
            }
        )

        return self.create(claim_data)

    def submit_claim(self, claim_id: str, clinic_id: str) -> Optional[Claim]:
        """Submit a claim"""
        claim = self.get(claim_id, clinic_id)
        if not claim or claim.status != ClaimStatus.DRAFT:
            return None

        claim.status = ClaimStatus.SUBMITTED
        claim.submitted_date = datetime.utcnow()

        self.db.commit()
        self.db.refresh(claim)
        return claim

    def approve_claim(
        self, 
        claim_id: str, 
        clinic_id: str, 
        approved_amount: Optional[float] = None
    ) -> Optional[Claim]:
        """Approve a claim"""
        claim = self.get(claim_id, clinic_id)
        if not claim or claim.status != ClaimStatus.SUBMITTED:
            return None

        claim.status = ClaimStatus.APPROVED
        claim.approved_date = datetime.utcnow()

        if approved_amount is not None:
            claim.approved_amount = approved_amount

        self.db.commit()
        self.db.refresh(claim)
        return claim

    def deny_claim(
        self, 
        claim_id: str, 
        clinic_id: str, 
        denial_reason: str
    ) -> Optional[Claim]:
        """Deny a claim"""
        claim = self.get(claim_id, clinic_id)
        if not claim or claim.status != ClaimStatus.SUBMITTED:
            return None

        claim.status = ClaimStatus.DENIED
        claim.denied_date = datetime.utcnow()
        claim.denial_reason = denial_reason

        self.db.commit()
        self.db.refresh(claim)
        return claim

    def get_claims_needing_appeal(self, clinic_id: str) -> List[Claim]:
        """Get denied claims that need appeal"""
        return self.db.query(Claim).filter(
            and_(
                Claim.clinic_id == clinic_id,
                Claim.status == ClaimStatus.DENIED,
                Claim.appeal_submitted_date.is_(None)
            )
        ).all()

    def submit_appeal(
        self, 
        claim_id: str, 
        clinic_id: str, 
        appeal_notes: Optional[str] = None
    ) -> Optional[Claim]:
        """Submit an appeal for a denied claim"""
        claim = self.get(claim_id, clinic_id)
        if not claim or claim.status != ClaimStatus.DENIED:
            return None

        claim.appeal_submitted_date = datetime.utcnow()
        if appeal_notes:
            claim.notes = appeal_notes

        self.db.commit()
        self.db.refresh(claim)
        return claim

    def get_claim_statistics(self, clinic_id: str) -> Dict[str, Any]:
        """Get claim statistics for dashboard"""
        total_claims = self.count(clinic_id)

        draft_claims = self.db.query(Claim).filter(
            and_(
                Claim.clinic_id == clinic_id,
                Claim.status == ClaimStatus.DRAFT
            )
        ).count()

        submitted_claims = self.db.query(Claim).filter(
            and_(
                Claim.clinic_id == clinic_id,
                Claim.status == ClaimStatus.SUBMITTED
            )
        ).count()

        approved_claims = self.db.query(Claim).filter(
            and_(
                Claim.clinic_id == clinic_id,
                Claim.status == ClaimStatus.APPROVED
            )
        ).count()

        denied_claims = self.db.query(Claim).filter(
            and_(
                Claim.clinic_id == clinic_id,
                Claim.status == ClaimStatus.DENIED
            )
        ).count()

        # Calculate approval rate
        processed_claims = approved_claims + denied_claims
        approval_rate = (approved_claims / processed_claims * 100) if processed_claims > 0 else 0

        # Calculate total revenue
        total_claim_amount = self.db.query(Claim).filter(
            and_(
                Claim.clinic_id == clinic_id,
                Claim.claim_amount.isnot(None)
            )
        ).with_entities(Claim.claim_amount).all()

        total_approved_amount = self.db.query(Claim).filter(
            and_(
                Claim.clinic_id == clinic_id,
                Claim.approved_amount.isnot(None)
            )
        ).with_entities(Claim.approved_amount).all()

        total_claim_value = sum(amount[0] for amount in total_claim_amount if amount[0])
        total_approved_value = sum(amount[0] for amount in total_approved_amount if amount[0])

        return {
            "total_claims": total_claims,
            "draft_claims": draft_claims,
            "submitted_claims": submitted_claims,
            "approved_claims": approved_claims,
            "denied_claims": denied_claims,
            "approval_rate": round(approval_rate, 2),
            "total_claim_value": total_claim_value,
            "total_approved_value": total_approved_value,
            "revenue_realization_rate": round(
                (total_approved_value / total_claim_value * 100) if total_claim_value > 0 else 0, 2
            )
        }

    def get_recent_claims(
        self, 
        clinic_id: str, 
        limit: int = 10
    ) -> List[Claim]:
        """Get recent claims for dashboard"""
        return self.db.query(Claim).filter(
            Claim.clinic_id == clinic_id
        ).order_by(desc(Claim.created_at)).limit(limit).all()
