"""
Reference Code Models - CPT, ICD-10, POS, Taxonomy
"""
from typing import Optional, Dict, Any
from pydantic import Field
from app.core.data_core.base_model import BaseDataModel


class MedicalServiceCode(BaseDataModel):
    """CPT/HCPCS codes for behavioral health services"""
    code: str = Field(..., min_length=5, max_length=5, description="5-character CPT/HCPCS code")
    description: str = Field(..., description="Official long description")
    service_type: str = Field(
        ..., 
        description="Individual Psychotherapy, Group Psychotherapy, Diagnostic Evaluation, etc."
    )
    min_duration_minutes: Optional[int] = Field(None, ge=0, description="Minimum session duration")
    max_duration_minutes: Optional[int] = Field(None, ge=0, description="Maximum session duration")
    is_add_on_code: bool = Field(default=False, description="Flag for add-on codes like +90840")
    requires_modifier_logic: bool = Field(default=False)
    is_active: bool = True
    effective_date: Optional[str] = None
    
    def validate_data(self) -> bool:
        """Validate medical service code"""
        if not self.code or len(self.code) != 5:
            return False
        if not self.description:
            return False
        if not self.service_type:
            return False
        if self.min_duration_minutes and self.max_duration_minutes:
            if self.min_duration_minutes > self.max_duration_minutes:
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
            "description": self.description,
            "service_type": self.service_type,
            "min_duration_minutes": self.min_duration_minutes,
            "max_duration_minutes": self.max_duration_minutes,
            "is_add_on_code": self.is_add_on_code,
            "requires_modifier_logic": self.requires_modifier_logic,
            "is_active": self.is_active,
            "effective_date": self.effective_date
        }


class DiagnosisCode(BaseDataModel):
    """ICD-10-CM diagnosis codes"""
    code: str = Field(..., description="ICD-10-CM code without punctuation (e.g., F331)")
    formatted_code: str = Field(..., description="ICD-10-CM code with punctuation (e.g., F33.1)")
    description: str = Field(..., description="Official code description")
    category_code: Optional[str] = Field(None, description="Three-character category (e.g., F33)")
    category_description: Optional[str] = None
    chapter: Optional[str] = Field(None, description="ICD-10 chapter (e.g., F01-F99)")
    is_behavioral_health: bool = Field(default=True)
    is_active: bool = True
    
    def validate_data(self) -> bool:
        """Validate diagnosis code"""
        if not self.code:
            return False
        if not self.description:
            return False
        # ICD-10 codes should be 3-7 characters
        if len(self.code) < 3 or len(self.code) > 7:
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
            "formatted_code": self.formatted_code,
            "description": self.description,
            "category_code": self.category_code,
            "category_description": self.category_description,
            "chapter": self.chapter,
            "is_behavioral_health": self.is_behavioral_health,
            "is_active": self.is_active
        }


class PlaceOfServiceCode(BaseDataModel):
    """Place of Service codes"""
    pos_code: str = Field(..., min_length=2, max_length=2, description="2-digit POS code")
    description: str = Field(..., description="Official description")
    category: Optional[str] = None
    typical_use_cases: Optional[str] = None
    is_active: bool = True
    
    def validate_data(self) -> bool:
        """Validate POS code"""
        if not self.pos_code or len(self.pos_code) != 2:
            return False
        if not self.description:
            return False
        return True
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "clinic_id": self.clinic_id,
            "pos_code": self.pos_code,
            "description": self.description,
            "category": self.category,
            "typical_use_cases": self.typical_use_cases,
            "is_active": self.is_active
        }


class ProviderTaxonomyCode(BaseDataModel):
    """Provider taxonomy codes"""
    taxonomy_code: str = Field(..., min_length=10, max_length=10, description="10-character taxonomy code")
    description: str = Field(..., description="Official description")
    classification: Optional[str] = None
    specialization: Optional[str] = None
    is_active: bool = True
    
    def validate_data(self) -> bool:
        """Validate taxonomy code"""
        if not self.taxonomy_code or len(self.taxonomy_code) != 10:
            return False
        if not self.description:
            return False
        return True
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "clinic_id": self.clinic_id,
            "taxonomy_code": self.taxonomy_code,
            "description": self.description,
            "classification": self.classification,
            "specialization": self.specialization,
            "is_active": self.is_active
        }

