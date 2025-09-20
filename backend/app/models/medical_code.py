"""
Medical Code Model
"""
from typing import Optional, Dict, Any
from pydantic import Field

from app.core.data_core.base_model import BaseDataModel


class MedicalCode(BaseDataModel):
    """
    Medical code data model for CPT, DSM, ICD codes
    """
    code: str = Field(..., min_length=1, max_length=20)
    code_type: str = Field(..., regex="^(CPT|DSM|ICD)$")
    description: str = Field(..., min_length=1, max_length=500)
    category: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, min_length=2, max_length=2)
    is_active: bool = Field(default=True)
    modifiers: list[str] = Field(default_factory=list)
    requirements: Dict[str, Any] = Field(default_factory=dict)
    
    def validate_data(self) -> bool:
        """Validate medical code data"""
        # Code validation
        if not self.code or len(self.code.strip()) < 1:
            return False
        
        # Code type validation
        if self.code_type not in ["CPT", "DSM", "ICD"]:
            return False
        
        # Description validation
        if not self.description or len(self.description.strip()) < 1:
            return False
        
        # State validation (if provided)
        if self.state and len(self.state) != 2:
            return False
        
        return True
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "clinic_id": self.clinic_id,
            "code": self.code,
            "code_type": self.code_type,
            "description": self.description,
            "category": self.category,
            "state": self.state,
            "is_active": self.is_active,
            "modifiers": self.modifiers,
            "requirements": self.requirements
        }
    
    def is_cpt_code(self) -> bool:
        """Check if this is a CPT code"""
        return self.code_type == "CPT"
    
    def is_dsm_code(self) -> bool:
        """Check if this is a DSM code"""
        return self.code_type == "DSM"
    
    def is_icd_code(self) -> bool:
        """Check if this is an ICD code"""
        return self.code_type == "ICD"
    
    def is_state_specific(self) -> bool:
        """Check if this code is state-specific"""
        return self.state is not None
    
    def matches_state(self, state: str) -> bool:
        """Check if this code matches the given state"""
        if not self.is_state_specific():
            return True  # Universal code
        return self.state == state.upper()
