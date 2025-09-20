"""
Medical code repository with specialized operations
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from .base_repository import BaseRepository
from app.models.database_models import MedicalCode, CodeType


class MedicalCodeRepository(BaseRepository[MedicalCode]):
    """Medical code repository with specialized operations"""
    
    def __init__(self, db: Session):
        super().__init__(db, MedicalCode)
    
    def get_codes_by_type(
        self, 
        clinic_id: str, 
        code_type: CodeType, 
        state: Optional[str] = None
    ) -> List[MedicalCode]:
        """Get medical codes by type and optionally by state"""
        query = self.db.query(MedicalCode).filter(
            and_(
                MedicalCode.clinic_id == clinic_id,
                MedicalCode.code_type == code_type,
                MedicalCode.is_active == True
            )
        )
        
        if state:
            query = query.filter(
                or_(
                    MedicalCode.state == state.upper(),
                    MedicalCode.state.is_(None)  # Universal codes
                )
            )
        
        return query.all()
    
    def get_cpt_codes(
        self, 
        clinic_id: str, 
        state: Optional[str] = None,
        duration: Optional[int] = None
    ) -> List[MedicalCode]:
        """Get CPT codes with optional duration filtering"""
        query = self.db.query(MedicalCode).filter(
            and_(
                MedicalCode.clinic_id == clinic_id,
                MedicalCode.code_type == CodeType.CPT,
                MedicalCode.is_active == True
            )
        )
        
        if state:
            query = query.filter(
                or_(
                    MedicalCode.state == state.upper(),
                    MedicalCode.state.is_(None)
                )
            )
        
        if duration is not None:
            query = query.filter(
                and_(
                    MedicalCode.min_duration <= duration,
                    MedicalCode.max_duration >= duration
                )
            )
        
        return query.all()
    
    def get_dsm_codes(self, clinic_id: str) -> List[MedicalCode]:
        """Get DSM codes"""
        return self.get_codes_by_type(clinic_id, CodeType.DSM)
    
    def get_icd_codes(self, clinic_id: str) -> List[MedicalCode]:
        """Get ICD codes"""
        return self.get_codes_by_type(clinic_id, CodeType.ICD)
    
    def get_code_by_code(
        self, 
        clinic_id: str, 
        code: str, 
        code_type: CodeType
    ) -> Optional[MedicalCode]:
        """Get specific code by code value and type"""
        return self.db.query(MedicalCode).filter(
            and_(
                MedicalCode.clinic_id == clinic_id,
                MedicalCode.code == code,
                MedicalCode.code_type == code_type,
                MedicalCode.is_active == True
            )
        ).first()
    
    def search_codes(
        self, 
        clinic_id: str, 
        search_term: str, 
        code_type: Optional[CodeType] = None
    ) -> List[MedicalCode]:
        """Search codes by description"""
        query = self.db.query(MedicalCode).filter(
            and_(
                MedicalCode.clinic_id == clinic_id,
                MedicalCode.is_active == True,
                MedicalCode.description.ilike(f"%{search_term}%")
            )
        )
        
        if code_type:
            query = query.filter(MedicalCode.code_type == code_type)
        
        return query.all()
    
    def get_codes_for_session(
        self, 
        clinic_id: str, 
        duration: int, 
        state: str, 
        service_type: str
    ) -> Dict[str, List[MedicalCode]]:
        """Get appropriate codes for a session"""
        cpt_codes = self.get_cpt_codes(clinic_id, state, duration)
        dsm_codes = self.get_dsm_codes(clinic_id)
        icd_codes = self.get_icd_codes(clinic_id)
        
        return {
            "cpt_codes": cpt_codes,
            "dsm_codes": dsm_codes,
            "icd_codes": icd_codes
        }
    
    def suggest_cpt_code_for_duration(
        self, 
        clinic_id: str, 
        duration: int, 
        state: str
    ) -> Optional[MedicalCode]:
        """Suggest best CPT code for session duration"""
        cpt_codes = self.get_cpt_codes(clinic_id, state, duration)
        
        if not cpt_codes:
            return None
        
        # Find the code that best matches the duration
        best_match = None
        min_diff = float('inf')
        
        for code in cpt_codes:
            if code.min_duration and code.max_duration:
                # Check if duration falls within range
                if code.min_duration <= duration <= code.max_duration:
                    return code
                
                # Calculate difference from ideal range
                mid_point = (code.min_duration + code.max_duration) / 2
                diff = abs(duration - mid_point)
                
                if diff < min_diff:
                    min_diff = diff
                    best_match = code
        
        return best_match
    
    def get_modifiers_for_code(
        self, 
        clinic_id: str, 
        cpt_code: str, 
        state: str
    ) -> List[str]:
        """Get applicable modifiers for a CPT code"""
        code = self.get_code_by_code(clinic_id, cpt_code, CodeType.CPT)
        
        if not code or not code.modifiers:
            return []
        
        # Filter modifiers by state if applicable
        applicable_modifiers = []
        for modifier in code.modifiers:
            # For now, return all modifiers
            # In a full implementation, you'd check state-specific rules
            applicable_modifiers.append(modifier)
        
        return applicable_modifiers
    
    def populate_initial_codes(self, clinic_id: str):
        """Populate initial medical codes for a clinic"""
        # Common psychotherapy CPT codes
        cpt_codes = [
            {
                "code": "90832",
                "code_type": CodeType.CPT,
                "description": "Psychotherapy, 30 minutes with patient and/or family member",
                "category": "Psychotherapy",
                "min_duration": 16,
                "max_duration": 37,
                "modifiers": ["95", "GT"],
                "requirements": {"individual_therapy": True}
            },
            {
                "code": "90834",
                "code_type": CodeType.CPT,
                "description": "Psychotherapy, 45 minutes with patient and/or family member",
                "category": "Psychotherapy",
                "min_duration": 38,
                "max_duration": 52,
                "modifiers": ["95", "GT"],
                "requirements": {"individual_therapy": True}
            },
            {
                "code": "90837",
                "code_type": CodeType.CPT,
                "description": "Psychotherapy, 60 minutes with patient and/or family member",
                "category": "Psychotherapy",
                "min_duration": 53,
                "max_duration": 89,
                "modifiers": ["95", "GT"],
                "requirements": {"individual_therapy": True}
            },
            {
                "code": "90847",
                "code_type": CodeType.CPT,
                "description": "Family psychotherapy (conjoint psychotherapy) (with patient present)",
                "category": "Family Therapy",
                "min_duration": 45,
                "max_duration": 90,
                "modifiers": ["95", "GT"],
                "requirements": {"family_therapy": True}
            }
        ]
        
        # Common DSM-5 codes
        dsm_codes = [
            {
                "code": "F32.9",
                "code_type": CodeType.DSM,
                "description": "Major depressive disorder, single episode, unspecified",
                "category": "Mood Disorders"
            },
            {
                "code": "F33.9",
                "code_type": CodeType.DSM,
                "description": "Major depressive disorder, recurrent, unspecified",
                "category": "Mood Disorders"
            },
            {
                "code": "F41.9",
                "code_type": CodeType.DSM,
                "description": "Anxiety disorder, unspecified",
                "category": "Anxiety Disorders"
            },
            {
                "code": "F43.10",
                "code_type": CodeType.DSM,
                "description": "Posttraumatic stress disorder, unspecified",
                "category": "Trauma and Stressor-Related Disorders"
            }
        ]
        
        # Add all codes to database
        for code_data in cpt_codes + dsm_codes:
            code_data["clinic_id"] = clinic_id
            self.create(code_data)
