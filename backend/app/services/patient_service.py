"""
Patient service with business logic
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime

from app.repositories.patient_repository import PatientRepository
from app.models.database_models import Patient, PreAuthorization, ServiceType


class PatientService:
    """Patient service with business logic"""

    def __init__(self, db: Session):
        self.db = db
        self.patient_repo = PatientRepository(db)

    def create_patient(self, clinic_id: str, patient_data: Dict[str, Any]) -> Patient:
        """Create a new patient with validation"""
        # Validate required fields
        required_fields = [
            'first_name', 'last_name', 'date_of_birth', 'gender', 'state',
            'insurance_name', 'policy_number', 'subscriber_id', 
            'relationship_to_subscriber', 'effective_date'
        ]

        for field in required_fields:
            if field not in patient_data or not patient_data[field]:
                raise ValueError(f"Missing required field: {field}")

        # Add clinic_id and created_by
        patient_data['clinic_id'] = clinic_id
        patient_data['created_by'] = patient_data.get('created_by')  # Will be set by auth

        return self.patient_repo.create(patient_data)

    def get_patient(self, patient_id: str, clinic_id: str) -> Optional[Patient]:
        """Get patient by ID"""
        return self.patient_repo.get(patient_id, clinic_id)

    def get_patients(
        self, 
        clinic_id: str, 
        skip: int = 0, 
        limit: int = 100,
        search: Optional[str] = None
    ) -> List[Patient]:
        """Get patients with optional search"""
        if search:
            return self.patient_repo.search_patients(clinic_id, search, skip, limit)
        return self.patient_repo.get_multi(clinic_id, skip, limit)

    def get_patients_with_pre_auths(
        self,
        clinic_id: str,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Get patients with their pre-authorizations included"""
        patients = self.get_patients(clinic_id, skip, limit, search)

        result = []
        for patient in patients:
            # Get pre-auths for this patient
            pre_auths = self.get_patient_pre_auths(
                patient.id, clinic_id, active_only=False
            )

            # Convert pre-auths to dict format
            pre_auths_dict = []
            for pa in pre_auths:
                pre_auths_dict.append(
                    {
                        "id": pa.id,
                        "auth_number": pa.auth_number,
                        "service_type": (
                            pa.service_type.value if pa.service_type else None
                        ),
                        "approved_sessions": pa.approved_sessions,
                        "used_sessions": pa.used_sessions,
                        "start_date": pa.start_date,
                        "end_date": pa.end_date,
                        "is_active": pa.is_active,
                        "payer_name": pa.payer_name,
                        "created_at": (
                            pa.created_at.isoformat() if pa.created_at else None
                        ),
                        "updated_at": (
                            pa.updated_at.isoformat() if pa.updated_at else None
                        ),
                    }
                )

            # Convert patient to dict with pre-auths
            patient_dict = {
                "id": patient.id,
                "demographics": {
                    "first_name": patient.first_name,
                    "last_name": patient.last_name,
                    "date_of_birth": patient.date_of_birth,
                    "gender": patient.gender,
                    "phone": patient.phone,
                    "email": patient.email,
                    "address": patient.address,
                    "city": patient.city,
                    "state": patient.state,
                    "zip_code": patient.zip_code,
                },
                "insurance": {
                    "insurance_name": patient.insurance_name,
                    "policy_number": patient.policy_number,
                    "group_number": patient.group_number,
                    "subscriber_id": patient.subscriber_id,
                    "relationship_to_subscriber": patient.relationship_to_subscriber,
                    "effective_date": patient.effective_date,
                    "expiration_date": patient.expiration_date,
                },
                "pre_auths": pre_auths_dict,
                "notes": patient.notes,
                "created_at": patient.created_at.isoformat(),
                "updated_at": patient.updated_at.isoformat(),
            }
            result.append(patient_dict)

        return result

    def update_patient(
        self, 
        patient_id: str, 
        clinic_id: str, 
        update_data: Dict[str, Any]
    ) -> Optional[Patient]:
        """Update patient information"""
        return self.patient_repo.update(patient_id, clinic_id, update_data)

    def delete_patient(self, patient_id: str, clinic_id: str) -> bool:
        """Delete patient"""
        return self.patient_repo.delete(patient_id, clinic_id)

    def add_pre_authorization(
        self, 
        patient_id: str, 
        clinic_id: str, 
        pre_auth_data: Dict[str, Any]
    ) -> Optional[PreAuthorization]:
        """Add pre-authorization to patient"""
        # Validate required fields
        required_fields = [
            'auth_number', 'service_type', 'approved_sessions', 
            'start_date', 'end_date'
        ]

        for field in required_fields:
            if field not in pre_auth_data or not pre_auth_data[field]:
                raise ValueError(f"Missing required field: {field}")

        # Normalize service_type to Enum
        if isinstance(pre_auth_data.get("service_type"), ServiceType):
            pass
        else:
            try:
                pre_auth_data["service_type"] = ServiceType(
                    str(pre_auth_data["service_type"])
                )
            except Exception:
                raise ValueError(
                    f"Invalid service_type: {pre_auth_data['service_type']}"
                )

        return self.patient_repo.add_pre_authorization(patient_id, clinic_id, pre_auth_data)

    def get_patient_pre_auths(
        self, 
        patient_id: str, 
        clinic_id: str, 
        active_only: bool = True
    ) -> List[PreAuthorization]:
        """Get patient's pre-authorizations"""
        return self.patient_repo.get_patient_pre_auths(patient_id, clinic_id, active_only)

    def update_pre_authorization(
        self, 
        pre_auth_id: str, 
        clinic_id: str, 
        update_data: Dict[str, Any]
    ) -> Optional[PreAuthorization]:
        """Update pre-authorization"""
        return self.patient_repo.update_pre_authorization(pre_auth_id, clinic_id, update_data)

    def get_patients_with_expiring_pre_auths(
        self, 
        clinic_id: str, 
        days_ahead: int = 30
    ) -> List[Patient]:
        """Get patients with expiring pre-authorizations"""
        return self.patient_repo.get_patients_with_expiring_pre_auths(clinic_id, days_ahead)

    def get_patient_statistics(self, clinic_id: str) -> Dict[str, Any]:
        """Get patient statistics for dashboard"""
        return self.patient_repo.get_patient_statistics(clinic_id)

    def validate_patient_data(self, patient_data: Dict[str, Any]) -> List[str]:
        """Validate patient data and return list of errors"""
        errors = []

        # Validate demographics
        if not patient_data.get('first_name'):
            errors.append("First name is required")

        if not patient_data.get('last_name'):
            errors.append("Last name is required")

        if not patient_data.get('date_of_birth'):
            errors.append("Date of birth is required")
        else:
            try:
                datetime.strptime(patient_data['date_of_birth'], '%Y-%m-%d')
            except ValueError:
                errors.append("Date of birth must be in YYYY-MM-DD format")

        if patient_data.get('gender') not in ['M', 'F', 'O', 'U']:
            errors.append("Gender must be M, F, O, or U")

        if not patient_data.get('state'):
            errors.append("State is required")
        elif len(patient_data['state']) != 2:
            errors.append("State must be 2 characters")

        # Validate insurance
        if not patient_data.get('insurance_name'):
            errors.append("Insurance name is required")

        if not patient_data.get('policy_number'):
            errors.append("Policy number is required")

        if not patient_data.get('subscriber_id'):
            errors.append("Subscriber ID is required")

        if patient_data.get('relationship_to_subscriber') not in ['self', 'spouse', 'child', 'other']:
            errors.append("Relationship to subscriber must be self, spouse, child, or other")

        if not patient_data.get('effective_date'):
            errors.append("Effective date is required")
        else:
            try:
                datetime.strptime(patient_data['effective_date'], '%Y-%m-%d')
            except ValueError:
                errors.append("Effective date must be in YYYY-MM-DD format")

        return errors

    def update_pre_authorization(
        self, patient_id: str, pre_auth_id: str, clinic_id: str, pre_auth_data: dict
    ):
        """Update pre-authorization for a patient"""
        try:
            # Get the pre-auth
            pre_auth = (
                self.db.query(PreAuthorization)
                .filter(
                    PreAuthorization.id == pre_auth_id,
                    PreAuthorization.patient_id == patient_id,
                    PreAuthorization.clinic_id == clinic_id,
                )
                .first()
            )

            if not pre_auth:
                return None

            # Update fields
            for field, value in pre_auth_data.items():
                if hasattr(pre_auth, field):
                    setattr(pre_auth, field, value)

            pre_auth.updated_at = datetime.utcnow()

            self.db.commit()
            return pre_auth

        except Exception as e:
            self.db.rollback()
            raise e

    def delete_pre_authorization(
        self, patient_id: str, pre_auth_id: str, clinic_id: str
    ):
        """Delete pre-authorization for a patient"""
        try:
            pre_auth = (
                self.db.query(PreAuthorization)
                .filter(
                    PreAuthorization.id == pre_auth_id,
                    PreAuthorization.patient_id == patient_id,
                    PreAuthorization.clinic_id == clinic_id,
                )
                .first()
            )

            if not pre_auth:
                return None

            self.db.delete(pre_auth)
            self.db.commit()
            return True

        except Exception as e:
            self.db.rollback()
            raise e
