"""
Payer Configuration and Rules Models
"""
from typing import Optional, Dict, Any
from datetime import date
from pydantic import BaseModel, Field
from app.core.data_core.base_model import BaseDataModel


class PayerConfiguration(BaseDataModel):
    """Payer master configuration"""
    payer_name: str = Field(..., min_length=1, max_length=200)
    payer_type: str = Field(..., description="Medicare, Medicaid, Commercial, etc.")
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    phone: Optional[str] = None
    contact_info: Optional[Dict[str, Any]] = Field(default_factory=dict)
    is_active: bool = True
    
    def validate_data(self) -> bool:
        """Validate payer configuration"""
        if not self.payer_name or len(self.payer_name.strip()) < 1:
            return False
        if not self.payer_type:
            return False
        return True
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "clinic_id": self.clinic_id,
            "payer_name": self.payer_name,
            "payer_type": self.payer_type,
            "address": self.address,
            "city": self.city,
            "state": self.state,
            "zip_code": self.zip_code,
            "phone": self.phone,
            "contact_info": self.contact_info,
            "is_active": self.is_active
        }


class PayerRuleSet(BaseDataModel):
    """
    Configurable payer-specific billing rules
    
    Allows flexible rule definition via JSON conditions and actions
    """
    payer_id: Optional[str] = None  # Null = global rule
    rule_type: str = Field(
        ..., 
        description="POS_TELEHEALTH_MODIFIER, REQUIRED_MODIFIER, SERVICE_NOT_COVERED, etc."
    )
    condition_json: Dict[str, Any] = Field(
        default_factory=dict,
        description="Conditions for rule application, e.g., {'service_code': ['90834'], 'pos_code': ['10']}"
    )
    action_json: Dict[str, Any] = Field(
        default_factory=dict,
        description="Action to take, e.g., {'apply_modifier': '95'}"
    )
    priority: int = Field(default=0, description="Priority for conflict resolution")
    effective_date_start: Optional[str] = None  # YYYY-MM-DD
    effective_date_end: Optional[str] = None  # YYYY-MM-DD
    is_active: bool = True
    
    def validate_data(self) -> bool:
        """Validate rule set"""
        if not self.rule_type:
            return False
        if not isinstance(self.condition_json, dict):
            return False
        if not isinstance(self.action_json, dict):
            return False
        return True
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "clinic_id": self.clinic_id,
            "payer_id": self.payer_id,
            "rule_type": self.rule_type,
            "condition_json": self.condition_json,
            "action_json": self.action_json,
            "priority": self.priority,
            "effective_date_start": self.effective_date_start,
            "effective_date_end": self.effective_date_end,
            "is_active": self.is_active
        }
    
    def is_effective(self, check_date: Optional[date] = None) -> bool:
        """Check if rule is currently effective"""
        if not self.is_active:
            return False
        
        if check_date is None:
            check_date = date.today()
        
        if self.effective_date_start:
            start_date = date.fromisoformat(self.effective_date_start)
            if check_date < start_date:
                return False
        
        if self.effective_date_end:
            end_date = date.fromisoformat(self.effective_date_end)
            if check_date > end_date:
                return False
        
        return True

