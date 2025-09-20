"""
Session Model
"""
from datetime import datetime
from typing import Optional
from pydantic import Field

from app.core.data_core.base_model import BaseDataModel


class Session(BaseDataModel):
    """
    Therapy session data model
    """
    patient_id: str = Field(..., description="Reference to patient")
    doctor_id: str = Field(..., description="Reference to doctor")
    duration: int = Field(..., ge=1, le=180, description="Session duration in minutes")
    assessment: str = Field(..., min_length=10, description="Clinical assessment")
    diagnosis: str = Field(..., min_length=5, description="Clinical diagnosis")
    treatment_plan: str = Field(..., min_length=10, description="Treatment plan")
    session_date: datetime = Field(default_factory=datetime.utcnow)
    cpt_code: Optional[str] = Field(None, description="Assigned CPT code")
    modifiers: list[str] = Field(default_factory=list, description="Medical modifiers")
    notes: Optional[str] = Field(None, description="Additional session notes")
    
    def validate_data(self) -> bool:
        """Validate session data"""
        # Validate duration is reasonable for therapy session
        if self.duration < 15 or self.duration > 180:
            return False
        
        # Validate required clinical fields
        if not self.assessment or len(self.assessment.strip()) < 10:
            return False
        
        if not self.diagnosis or len(self.diagnosis.strip()) < 5:
            return False
        
        if not self.treatment_plan or len(self.treatment_plan.strip()) < 10:
            return False
        
        return True
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "clinic_id": self.clinic_id,
            "patient_id": self.patient_id,
            "doctor_id": self.doctor_id,
            "duration": self.duration,
            "assessment": self.assessment,
            "diagnosis": self.diagnosis,
            "treatment_plan": self.treatment_plan,
            "session_date": self.session_date.isoformat(),
            "cpt_code": self.cpt_code,
            "modifiers": self.modifiers,
            "notes": self.notes
        }
    
    def get_suggested_cpt_code(self) -> str:
        """
        Suggest CPT code based on session duration
        Following standard psychotherapy codes:
        - 90834: 45 minutes
        - 90837: 60 minutes
        - 90847: 90 minutes (family therapy)
        """
        if self.duration <= 45:
            return "90834"
        elif self.duration <= 60:
            return "90837"
        elif self.duration <= 90:
            return "90847"
        else:
            return "90837"  # Default to 60-minute code for longer sessions
    
    def is_telehealth(self) -> bool:
        """Check if session was conducted via telehealth"""
        # This would be determined by session location or other factors
        # For now, return False as default
        return False
