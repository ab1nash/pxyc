"""
Patient Model
"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, String, DateTime, JSON, Text
from sqlalchemy.orm import relationship

from app.core.data_core.base_model import BaseDataModel
from app.core.data_core.data_schema import Demographics, InsuranceInfo, PreAuthorization
from app.core.data_core.data_interface import DataInterface


class Patient(BaseDataModel):
    """
    Patient data model
    """
    demographics: Demographics
    insurance: InsuranceInfo
    pre_auths: List[PreAuthorization] = []
    notes: Optional[str] = None
    
    def validate_data(self) -> bool:
        """Validate patient data"""
        # Validate demographics
        if not self.demographics.validate_data():
            return False
        
        # Validate insurance info
        if not self.insurance.validate_data():
            return False
        
        # Validate pre-authorizations
        for pre_auth in self.pre_auths:
            if not pre_auth.validate_data():
                return False
        
        return True
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "clinic_id": self.clinic_id,
            "demographics": self.demographics.dict(),
            "insurance": self.insurance.dict(),
            "pre_auths": [pa.dict() for pa in self.pre_auths],
            "notes": self.notes
        }
    
    def get_full_name(self) -> str:
        """Get patient's full name"""
        return f"{self.demographics.first_name} {self.demographics.last_name}"
    
    def get_active_pre_auths(self) -> List[PreAuthorization]:
        """Get active pre-authorizations"""
        current_date = datetime.now().date()
        return [
            pa for pa in self.pre_auths 
            if pa.is_active and 
            datetime.strptime(pa.end_date, "%Y-%m-%d").date() >= current_date
        ]
    
    def has_expiring_pre_auths(self, days_ahead: int = 30) -> bool:
        """Check if patient has pre-auths expiring soon"""
        current_date = datetime.now().date()
        for pa in self.pre_auths:
            if pa.is_active:
                end_date = datetime.strptime(pa.end_date, "%Y-%m-%d").date()
                days_until_expiry = (end_date - current_date).days
                if 0 <= days_until_expiry <= days_ahead:
                    return True
        return False
