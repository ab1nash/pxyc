"""
Claim Model
"""
from datetime import datetime
from typing import List, Optional
from pydantic import Field

from app.core.data_core.base_model import BaseDataModel
from app.core.data_core.data_schema import ClaimStatus


class Claim(BaseDataModel):
    """
    Insurance claim data model
    """
    session_id: str = Field(..., description="Reference to session")
    patient_id: str = Field(..., description="Reference to patient")
    cpt_codes: List[str] = Field(default_factory=list, description="CPT codes")
    dsm_codes: List[str] = Field(default_factory=list, description="DSM-5 codes")
    icd_codes: List[str] = Field(default_factory=list, description="ICD-10 codes")
    modifiers: List[str] = Field(default_factory=list, description="Medical modifiers")
    status: ClaimStatus = Field(default=ClaimStatus.SUBMITTED)
    submitted_date: Optional[datetime] = Field(None)
    approved_date: Optional[datetime] = Field(None)
    denied_date: Optional[datetime] = Field(None)
    denial_reason: Optional[str] = Field(None)
    claim_amount: Optional[float] = Field(None, ge=0)
    approved_amount: Optional[float] = Field(None, ge=0)
    insurance_claim_id: Optional[str] = Field(None, description="Insurance provider's claim ID")
    notes: Optional[str] = Field(None)
    
    def validate_data(self) -> bool:
        """Validate claim data"""
        # Must have at least one CPT code
        if not self.cpt_codes:
            return False
        
        # Status-specific validations
        if self.status == ClaimStatus.SUBMITTED and not self.submitted_date:
            return False
        
        if self.status == ClaimStatus.APPROVED and not self.approved_date:
            return False
        
        if self.status == ClaimStatus.DENIED and not self.denied_date:
            return False
        
        # Amount validations
        if self.claim_amount is not None and self.claim_amount < 0:
            return False
        
        if self.approved_amount is not None and self.approved_amount < 0:
            return False
        
        return True
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "clinic_id": self.clinic_id,
            "session_id": self.session_id,
            "patient_id": self.patient_id,
            "cpt_codes": self.cpt_codes,
            "dsm_codes": self.dsm_codes,
            "icd_codes": self.icd_codes,
            "modifiers": self.modifiers,
            "status": self.status.value,
            "submitted_date": self.submitted_date.isoformat() if self.submitted_date else None,
            "approved_date": self.approved_date.isoformat() if self.approved_date else None,
            "denied_date": self.denied_date.isoformat() if self.denied_date else None,
            "denial_reason": self.denial_reason,
            "claim_amount": self.claim_amount,
            "approved_amount": self.approved_amount,
            "insurance_claim_id": self.insurance_claim_id,
            "notes": self.notes
        }
    
    def submit(self):
        """Mark claim as submitted"""
        self.status = ClaimStatus.SUBMITTED
        self.submitted_date = datetime.utcnow()
        self.update_timestamp()
    
    def approve(self, approved_amount: Optional[float] = None):
        """Mark claim as approved"""
        self.status = ClaimStatus.APPROVED
        self.approved_date = datetime.utcnow()
        if approved_amount is not None:
            self.approved_amount = approved_amount
        self.update_timestamp()
    
    def deny(self, reason: str):
        """Mark claim as denied"""
        self.status = ClaimStatus.DENIED
        self.denied_date = datetime.utcnow()
        self.denial_reason = reason
        self.update_timestamp()
    
    def is_denied(self) -> bool:
        """Check if claim is denied"""
        return self.status == ClaimStatus.DENIED
    
    def is_approved(self) -> bool:
        """Check if claim is approved"""
        return self.status == ClaimStatus.APPROVED
    
    def is_pending(self) -> bool:
        """Check if claim is pending"""
        return self.status == ClaimStatus.SUBMITTED
