"""
Claim service with business logic
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime

from app.repositories.claim_repository import ClaimRepository
from app.models.database_models import Claim, ClaimStatus


class ClaimService:
    """Claim service with business logic"""
    
    def __init__(self, db: Session):
        self.db = db
        self.claim_repo = ClaimRepository(db)
    
    def create_claim(self, clinic_id: str, claim_data: Dict[str, Any]) -> Claim:
        """Create a new claim with validation"""
        # Validate required fields
        required_fields = ['session_id', 'patient_id', 'cpt_codes']
        
        for field in required_fields:
            if field not in claim_data or not claim_data[field]:
                raise ValueError(f"Missing required field: {field}")
        
        # Add clinic_id
        claim_data['clinic_id'] = clinic_id
        
        # Set default status
        if 'status' not in claim_data:
            claim_data['status'] = ClaimStatus.DRAFT
        
        return self.claim_repo.create(claim_data)
    
    def create_claim_from_session(
        self, 
        session_id: str, 
        clinic_id: str, 
        additional_data: Optional[Dict[str, Any]] = None
    ) -> Optional[Claim]:
        """Create claim from session data"""
        claim_data = additional_data or {}
        return self.claim_repo.create_claim_from_session(session_id, clinic_id, claim_data)
    
    def get_claim(self, claim_id: str, clinic_id: str) -> Optional[Claim]:
        """Get claim by ID"""
        return self.claim_repo.get(claim_id, clinic_id)
    
    def get_claims(
        self, 
        clinic_id: str, 
        skip: int = 0, 
        limit: int = 100,
        status: Optional[ClaimStatus] = None,
        patient_id: Optional[str] = None
    ) -> List[Claim]:
        """Get claims with optional filtering"""
        if status:
            return self.claim_repo.get_claims_by_status(clinic_id, status, skip, limit)
        elif patient_id:
            return self.claim_repo.get_claims_by_patient(patient_id, clinic_id, skip, limit)
        else:
            return self.claim_repo.get_multi(clinic_id, skip, limit)
    
    def update_claim(
        self, 
        claim_id: str, 
        clinic_id: str, 
        update_data: Dict[str, Any]
    ) -> Optional[Claim]:
        """Update claim information"""
        return self.claim_repo.update(claim_id, clinic_id, update_data)
    
    def delete_claim(self, claim_id: str, clinic_id: str) -> bool:
        """Delete claim"""
        return self.claim_repo.delete(claim_id, clinic_id)
    
    def submit_claim(self, claim_id: str, clinic_id: str) -> Optional[Claim]:
        """Submit a claim for processing"""
        return self.claim_repo.submit_claim(claim_id, clinic_id)
    
    def approve_claim(
        self, 
        claim_id: str, 
        clinic_id: str, 
        approved_amount: Optional[float] = None
    ) -> Optional[Claim]:
        """Approve a claim"""
        return self.claim_repo.approve_claim(claim_id, clinic_id, approved_amount)
    
    def deny_claim(
        self, 
        claim_id: str, 
        clinic_id: str, 
        denial_reason: str
    ) -> Optional[Claim]:
        """Deny a claim"""
        return self.claim_repo.deny_claim(claim_id, clinic_id, denial_reason)
    
    def get_denied_claims(self, clinic_id: str) -> List[Claim]:
        """Get denied claims"""
        return self.claim_repo.get_denied_claims(clinic_id)
    
    def get_pending_claims(self, clinic_id: str) -> List[Claim]:
        """Get pending claims"""
        return self.claim_repo.get_pending_claims(clinic_id)
    
    def get_approved_claims(self, clinic_id: str) -> List[Claim]:
        """Get approved claims"""
        return self.claim_repo.get_approved_claims(clinic_id)
    
    def get_claims_needing_appeal(self, clinic_id: str) -> List[Claim]:
        """Get claims that need appeal"""
        return self.claim_repo.get_claims_needing_appeal(clinic_id)
    
    def submit_appeal(
        self, 
        claim_id: str, 
        clinic_id: str, 
        appeal_notes: Optional[str] = None
    ) -> Optional[Claim]:
        """Submit an appeal for a denied claim"""
        return self.claim_repo.submit_appeal(claim_id, clinic_id, appeal_notes)
    
    def get_claim_statistics(self, clinic_id: str) -> Dict[str, Any]:
        """Get claim statistics for dashboard"""
        return self.claim_repo.get_claim_statistics(clinic_id)
    
    def get_recent_claims(self, clinic_id: str, limit: int = 10) -> List[Claim]:
        """Get recent claims for dashboard"""
        return self.claim_repo.get_recent_claims(clinic_id, limit)
    
    def validate_claim_data(self, claim_data: Dict[str, Any]) -> List[str]:
        """Validate claim data and return list of errors"""
        errors = []
        
        # Validate required fields
        required_fields = ['session_id', 'patient_id', 'cpt_codes']
        for field in required_fields:
            if not claim_data.get(field):
                errors.append(f"{field.replace('_', ' ').title()} is required")
        
        # Validate CPT codes
        if claim_data.get('cpt_codes'):
            if not isinstance(claim_data['cpt_codes'], list):
                errors.append("CPT codes must be a list")
            elif len(claim_data['cpt_codes']) == 0:
                errors.append("At least one CPT code is required")
        
        # Validate amounts
        if claim_data.get('claim_amount') is not None:
            if not isinstance(claim_data['claim_amount'], (int, float)) or claim_data['claim_amount'] < 0:
                errors.append("Claim amount must be a positive number")
        
        if claim_data.get('approved_amount') is not None:
            if not isinstance(claim_data['approved_amount'], (int, float)) or claim_data['approved_amount'] < 0:
                errors.append("Approved amount must be a positive number")
        
        # Validate status
        if claim_data.get('status'):
            valid_statuses = [e.value for e in ClaimStatus]
            if claim_data['status'] not in valid_statuses:
                errors.append(f"Status must be one of: {', '.join(valid_statuses)}")
        
        return errors
