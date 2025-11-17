"""
Medical code service with business logic
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session

from app.repositories.medical_code_repository import MedicalCodeRepository
from app.models.database_models import MedicalCode, CodeType


class MedicalCodeService:
    """Medical code service with business logic"""

    def __init__(self, db: Session):
        self.db = db
        self.medical_code_repo = MedicalCodeRepository(db)

    def get_codes_by_type(
        self, 
        clinic_id: str, 
        code_type: str, 
        state: Optional[str] = None
    ) -> List[MedicalCode]:
        """Get medical codes by type"""
        try:
            code_type_enum = CodeType(code_type)
        except ValueError:
            raise ValueError(f"Invalid code type: {code_type}")

        return self.medical_code_repo.get_codes_by_type(clinic_id, code_type_enum, state)

    def get_cpt_codes(
        self, 
        clinic_id: str, 
        state: Optional[str] = None,
        duration: Optional[int] = None
    ) -> List[MedicalCode]:
        """Get CPT codes with optional filtering"""
        return self.medical_code_repo.get_cpt_codes(clinic_id, state, duration)

    def get_dsm_codes(
        self, clinic_id: str, state: Optional[str] = None
    ) -> List[MedicalCode]:
        """Get DSM codes, optionally filtered by state"""
        return self.medical_code_repo.get_codes_by_type(clinic_id, CodeType.DSM, state)

    def get_icd_codes(
        self, clinic_id: str, state: Optional[str] = None
    ) -> List[MedicalCode]:
        """Get ICD codes, optionally filtered by state"""
        return self.medical_code_repo.get_codes_by_type(clinic_id, CodeType.ICD, state)

    def get_medical_code(self, code_id: str, clinic_id: str) -> Optional[MedicalCode]:
        """Get medical code by ID"""
        return self.medical_code_repo.get(code_id, clinic_id)

    def get_code_by_code(
        self, 
        clinic_id: str, 
        code: str, 
        code_type: str
    ) -> Optional[MedicalCode]:
        """Get specific code by code value and type"""
        try:
            code_type_enum = CodeType(code_type)
        except ValueError:
            raise ValueError(f"Invalid code type: {code_type}")

        return self.medical_code_repo.get_code_by_code(clinic_id, code, code_type_enum)

    def search_codes(
        self, 
        clinic_id: str, 
        search_term: str, 
        code_type: Optional[str] = None
    ) -> List[MedicalCode]:
        """Search codes by description"""
        code_type_enum = None
        if code_type:
            try:
                code_type_enum = CodeType(code_type)
            except ValueError:
                raise ValueError(f"Invalid code type: {code_type}")

        return self.medical_code_repo.search_codes(clinic_id, search_term, code_type_enum)

    def get_codes_for_session(
        self, 
        clinic_id: str, 
        duration: int, 
        state: str, 
        service_type: str
    ) -> Dict[str, List[MedicalCode]]:
        """Get appropriate codes for a session"""
        return self.medical_code_repo.get_codes_for_session(clinic_id, duration, state, service_type)

    def suggest_cpt_code_for_duration(
        self, 
        clinic_id: str, 
        duration: int, 
        state: str
    ) -> Optional[MedicalCode]:
        """Suggest best CPT code for session duration"""
        return self.medical_code_repo.suggest_cpt_code_for_duration(clinic_id, duration, state)

    def get_modifiers_for_code(
        self, 
        clinic_id: str, 
        cpt_code: str, 
        state: str
    ) -> List[str]:
        """Get applicable modifiers for a CPT code"""
        return self.medical_code_repo.get_modifiers_for_code(clinic_id, cpt_code, state)

    def create_code(self, clinic_id: str, code_data: Dict[str, Any]) -> MedicalCode:
        """Create a new medical code"""
        # Validate required fields
        required_fields = ['code', 'code_type', 'description']

        for field in required_fields:
            if field not in code_data or not code_data[field]:
                raise ValueError(f"Missing required field: {field}")

        # Validate code_type
        try:
            code_data['code_type'] = CodeType(code_data['code_type'])
        except ValueError:
            raise ValueError(f"Invalid code type: {code_data['code_type']}")

        # Add clinic_id
        code_data['clinic_id'] = clinic_id

        return self.medical_code_repo.create(code_data)

    def update_code(
        self, 
        code_id: str, 
        clinic_id: str, 
        update_data: Dict[str, Any]
    ) -> Optional[MedicalCode]:
        """Update medical code"""
        return self.medical_code_repo.update(code_id, clinic_id, update_data)

    def delete_code(self, code_id: str, clinic_id: str) -> bool:
        """Delete medical code"""
        return self.medical_code_repo.delete(code_id, clinic_id)

    def populate_initial_codes(self, clinic_id: str):
        """Populate initial medical codes for a clinic"""
        self.medical_code_repo.populate_initial_codes(clinic_id)

    def get_code_statistics(self, clinic_id: str) -> Dict[str, Any]:
        """Get medical code statistics"""
        total_codes = self.medical_code_repo.count(clinic_id)

        cpt_codes = self.medical_code_repo.get_codes_by_type(clinic_id, CodeType.CPT)
        dsm_codes = self.medical_code_repo.get_codes_by_type(clinic_id, CodeType.DSM)
        icd_codes = self.medical_code_repo.get_codes_by_type(clinic_id, CodeType.ICD)

        return {
            "total_codes": total_codes,
            "cpt_codes": len(cpt_codes),
            "dsm_codes": len(dsm_codes),
            "icd_codes": len(icd_codes)
        }

    def validate_code_data(self, code_data: Dict[str, Any]) -> List[str]:
        """Validate medical code data and return list of errors"""
        errors = []

        # Validate required fields
        required_fields = ['code', 'code_type', 'description']
        for field in required_fields:
            if not code_data.get(field):
                errors.append(f"{field.replace('_', ' ').title()} is required")

        # Validate code_type
        if code_data.get('code_type'):
            valid_types = [e.value for e in CodeType]
            if code_data['code_type'] not in valid_types:
                errors.append(f"Code type must be one of: {', '.join(valid_types)}")

        # Validate duration fields for CPT codes
        if code_data.get('code_type') == 'CPT':
            if code_data.get('min_duration') is not None:
                if not isinstance(code_data['min_duration'], int) or code_data['min_duration'] < 0:
                    errors.append("Minimum duration must be a non-negative integer")

            if code_data.get('max_duration') is not None:
                if not isinstance(code_data['max_duration'], int) or code_data['max_duration'] < 0:
                    errors.append("Maximum duration must be a non-negative integer")

            if (code_data.get('min_duration') is not None and 
                code_data.get('max_duration') is not None and
                code_data['min_duration'] > code_data['max_duration']):
                errors.append("Minimum duration cannot be greater than maximum duration")

        return errors
