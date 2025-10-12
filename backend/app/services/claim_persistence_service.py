"""
Claim Persistence Service - Database operations for claims

Handles CRUD operations for claims and claim-related entities,
ensuring data integrity and transactional consistency.
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
import json
from sqlalchemy.orm import Session

from app.models.canonical_claim import CanonicalClaimModel
from app.models.database_models import Claim, ClaimStatus
from app.database import get_db


class ClaimPersistenceService:
    """
    Claim Persistence Service
    
    Manages database operations for claims, storing both:
    1. The complete CanonicalClaimModel as JSON (for future reprocessing)
    2. Key claim metadata for querying and reporting
    """
    
    def __init__(self, clinic_id: str, db: Optional[Session] = None):
        """
        Initialize service with clinic context
        
        Args:
            clinic_id: Clinic identifier for multi-tenant data isolation
            db: Optional database session (for testing or when session already exists)
        """
        self.clinic_id = clinic_id
        self.db = db
        self._own_session = db is None
    
    def _get_db(self) -> Session:
        """Get database session"""
        if self.db:
            return self.db
        # Create new session if not provided
        return next(get_db())
    
    def save_claim(
        self, 
        canonical_claim: CanonicalClaimModel, 
        pdf_file_path: Optional[str] = None
    ) -> str:
        """
        Save claim to database
        
        Args:
            canonical_claim: The canonical claim model to persist
            pdf_file_path: Optional path to generated PDF file
            
        Returns:
            Claim ID
        """
        self.log(f"Saving claim {canonical_claim.claim_id}")
        
        db = self._get_db()
        
        try:
            # Map canonical status to Claim model status
            status_mapping = {
                "generated": ClaimStatus.PENDING,
                "submitted": ClaimStatus.SUBMITTED,
                "accepted": ClaimStatus.APPROVED,
                "rejected": ClaimStatus.DENIED,
                "paid": ClaimStatus.APPROVED,
                "denied": ClaimStatus.DENIED
            }
            claim_status = status_mapping.get(canonical_claim.status, ClaimStatus.PENDING)
            
            # Check if claim already exists
            existing_claim = db.query(Claim).filter(Claim.id == canonical_claim.claim_id).first()
            
            if existing_claim:
                # Update existing claim
                existing_claim.cpt_codes = [line.cpt_code for line in canonical_claim.service_lines]
                existing_claim.icd_codes = [d.code for d in canonical_claim.diagnoses]
                existing_claim.modifiers = [mod for line in canonical_claim.service_lines for mod in line.modifiers]
                existing_claim.status = claim_status
                existing_claim.claim_amount = canonical_claim.claim_totals.total_charges
                existing_claim.canonical_claim_json = json.loads(canonical_claim.json())
                if pdf_file_path:
                    existing_claim.notes = f"PDF Path: {pdf_file_path}"
                existing_claim.updated_at = datetime.utcnow()
            else:
                # Generate claim number: CLM-YYYYMMDD-XXXX format
                date_str = datetime.utcnow().strftime('%Y%m%d')
                # Get count of claims created today for this clinic
                today_count = db.query(Claim).filter(
                    Claim.clinic_id == self.clinic_id,
                    Claim.claim_number.like(f'CLM-{date_str}%')
                ).count()
                claim_number = f"CLM-{date_str}-{today_count + 1:04d}"
                
                # Create new claim
                claim = Claim(
                    id=canonical_claim.claim_id,
                    clinic_id=self.clinic_id,
                    session_id=canonical_claim.encounter_id or "",
                    patient_id=canonical_claim.patient_id,
                    claim_number=claim_number,
                    cpt_codes=[line.cpt_code for line in canonical_claim.service_lines],
                    icd_codes=[d.code for d in canonical_claim.diagnoses],
                    modifiers=[mod for line in canonical_claim.service_lines for mod in line.modifiers],
                    status=claim_status,
                    submitted_date=canonical_claim.generated_date if canonical_claim.status == "submitted" else None,
                    claim_amount=canonical_claim.claim_totals.total_charges,
                    canonical_claim_json=json.loads(canonical_claim.json()),
                    notes=f"PDF Path: {pdf_file_path}" if pdf_file_path else None
                )
                db.add(claim)
            
            db.commit()
            self.log(f"Claim {canonical_claim.claim_id} saved successfully")
            
            return canonical_claim.claim_id
        except Exception as e:
            db.rollback()
            self.log(f"Error saving claim: {str(e)}", "ERROR")
            raise
    
    def get_claim(self, claim_id: str) -> Optional[CanonicalClaimModel]:
        """
        Retrieve claim by ID
        
        Args:
            claim_id: The claim identifier
            
        Returns:
            CanonicalClaimModel or None if not found
        """
        self.log(f"Retrieving claim {claim_id}")
        
        db = self._get_db()
        
        try:
            claim = db.query(Claim).filter(
                Claim.id == claim_id,
                Claim.clinic_id == self.clinic_id
            ).first()
            
            if not claim:
                self.log(f"Claim {claim_id} not found", "WARN")
                return None
            
            if not claim.canonical_claim_json:
                self.log(f"Claim {claim_id} has no canonical data", "WARN")
                return None
            
            # Parse JSON back to CanonicalClaimModel
            canonical_claim = CanonicalClaimModel.parse_obj(claim.canonical_claim_json)
            
            self.log(f"Claim {claim_id} retrieved successfully")
            return canonical_claim
            
        except Exception as e:
            self.log(f"Error retrieving claim: {str(e)}", "ERROR")
            return None
    
    def update_claim_status(
        self, 
        claim_id: str, 
        new_status: str, 
        notes: Optional[str] = None
    ) -> bool:
        """
        Update claim status
        
        Args:
            claim_id: The claim identifier
            new_status: New status (submitted, accepted, rejected, paid, denied)
            notes: Optional notes about status change
            
        Returns:
            True if updated successfully
        """
        self.log(f"Updating claim {claim_id} status to {new_status}")
        
        # In production:
        # claim = db.query(ClaimRecord).filter_by(claim_id=claim_id).first()
        # if claim:
        #     claim.status = new_status
        #     if new_status == "submitted":
        #         claim.submitted_date = datetime.utcnow()
        #     db.commit()
        #     return True
        
        return True  # Mock
    
    def search_claims(
        self, 
        patient_id: Optional[str] = None,
        status: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Search claims with filters
        
        Args:
            patient_id: Filter by patient
            status: Filter by status
            date_from: Filter by date range (start)
            date_to: Filter by date range (end)
            limit: Max results to return
            
        Returns:
            List of claim summary dictionaries
        """
        self.log(f"Searching claims with filters")
        
        # In production: build query with filters
        # claims = db.query(ClaimRecord).filter(...)
        
        return []  # Mock
    
    def delete_claim(self, claim_id: str) -> bool:
        """
        Delete claim (soft delete, mark as cancelled)
        
        Args:
            claim_id: The claim identifier
            
        Returns:
            True if deleted successfully
        """
        self.log(f"Deleting claim {claim_id}")
        
        # In production: soft delete by setting status to "cancelled"
        return self.update_claim_status(claim_id, "cancelled")
    
    def get_claim_statistics(self) -> Dict[str, Any]:
        """
        Get claim statistics for the clinic
        
        Returns:
            Dictionary with claim counts by status
        """
        # In production: aggregate queries
        stats = {
            "total_claims": 0,
            "submitted": 0,
            "accepted": 0,
            "rejected": 0,
            "paid": 0,
            "denied": 0,
            "total_charges": 0.0,
            "total_paid": 0.0
        }
        
        return stats
    
    def log(self, message: str, level: str = "INFO"):
        """Helper method for logging"""
        print(f"[{level}] ClaimPersistenceService: {message}")

