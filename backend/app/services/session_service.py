"""
Session service with business logic
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from sqlalchemy import and_, or_, func

from app.repositories.session_repository import SessionRepository
from app.models.database_models import (
    Session as SessionModel,
    ServiceType,
    PreAuthorization,
)


class SessionService:
    """Session service with business logic"""

    def __init__(self, db: Session):
        self.db = db
        self.session_repo = SessionRepository(db)

    def create_session(self, clinic_id: str, session_data: Dict[str, Any]) -> SessionModel:
        """Create a new session with validation"""
        # Validate required fields
        required_fields = [
            'patient_id', 'doctor_id', 'session_date', 'duration', 
            'service_type', 'assessment', 'diagnosis', 'treatment_plan'
        ]

        for field in required_fields:
            if field not in session_data or not session_data[field]:
                raise ValueError(f"Missing required field: {field}")

        # Normalize service_type to Enum
        if isinstance(session_data.get("service_type"), ServiceType):
            pass
        else:
            try:
                session_data["service_type"] = ServiceType(
                    str(session_data["service_type"])
                )
            except Exception:
                raise ValueError(
                    f"Invalid service_type: {session_data['service_type']}"
                )

        # Add clinic_id
        session_data['clinic_id'] = clinic_id

        # Suggest CPT code based on duration
        suggested_cpt = self.session_repo.suggest_cpt_code(session_data['duration'])
        if suggested_cpt:
            session_data['cpt_code'] = suggested_cpt
            session_data['cpt_code_manual'] = False

        return self.session_repo.create(session_data)

    def get_session(self, session_id: str, clinic_id: str) -> Optional[SessionModel]:
        """Get session by ID"""
        return self.session_repo.get(session_id, clinic_id)

    def get_sessions(
        self, 
        clinic_id: str, 
        skip: int = 0, 
        limit: int = 100,
        patient_id: Optional[str] = None,
        doctor_id: Optional[str] = None
    ) -> List[SessionModel]:
        """Get sessions with optional filtering"""
        if patient_id:
            return self.session_repo.get_sessions_by_patient(patient_id, clinic_id, skip, limit)
        elif doctor_id:
            return self.session_repo.get_sessions_by_doctor(doctor_id, clinic_id, skip, limit)
        else:
            return self.session_repo.get_multi(clinic_id, skip, limit)

    def update_session(
        self, 
        session_id: str, 
        clinic_id: str, 
        update_data: Dict[str, Any]
    ) -> Optional[SessionModel]:
        """Update session information"""
        return self.session_repo.update(session_id, clinic_id, update_data)

    def delete_session(self, session_id: str, clinic_id: str) -> bool:
        """Delete session"""
        return self.session_repo.delete(session_id, clinic_id)

    def code_session(
        self, 
        session_id: str, 
        clinic_id: str, 
        coding_data: Dict[str, Any]
    ) -> Optional[SessionModel]:
        """Code a session with medical codes"""
        # Validate coding data
        if 'cpt_code' not in coding_data:
            raise ValueError("CPT code is required for session coding")

        # Mark as manually coded if not AI-suggested
        coding_data['cpt_code_manual'] = coding_data.get('cpt_code_manual', True)
        coding_data['is_coded'] = True
        coding_data['is_ready_for_claim'] = True

        return self.session_repo.update_session_coding(session_id, clinic_id, coding_data)

    def get_uncoded_sessions(self, clinic_id: str) -> List[SessionModel]:
        """Get sessions that need coding"""
        return self.session_repo.get_uncoded_sessions(clinic_id)

    def get_sessions_ready_for_claim(self, clinic_id: str) -> List[SessionModel]:
        """Get sessions ready for claim generation"""
        return self.session_repo.get_sessions_ready_for_claim(clinic_id)

    def get_telehealth_sessions(
        self, 
        clinic_id: str, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[SessionModel]:
        """Get telehealth sessions"""
        return self.session_repo.get_telehealth_sessions(clinic_id, skip, limit)

    def get_session_statistics(self, clinic_id: str) -> Dict[str, Any]:
        """Get session statistics for dashboard"""
        return self.session_repo.get_session_statistics(clinic_id)

    def get_recent_sessions(
        self, 
        clinic_id: str, 
        days: int = 7, 
        limit: int = 10
    ) -> List[SessionModel]:
        """Get recent sessions for dashboard"""
        return self.session_repo.get_recent_sessions(clinic_id, days, limit)

    def suggest_cpt_code(self, duration: int) -> str:
        """Suggest CPT code for session duration"""
        return self.session_repo.suggest_cpt_code(duration)

    def validate_session_data(self, session_data: Dict[str, Any]) -> List[str]:
        """Validate session data and return list of errors"""
        errors = []

        # Validate required fields
        required_fields = [
            'patient_id', 'doctor_id', 'session_date', 'duration',
            'service_type', 'assessment', 'diagnosis', 'treatment_plan'
        ]

        for field in required_fields:
            if not session_data.get(field):
                errors.append(f"{field.replace('_', ' ').title()} is required")

        # Validate duration
        if session_data.get('duration'):
            duration = session_data['duration']
            if not isinstance(duration, int) or duration < 1 or duration > 180:
                errors.append("Duration must be between 1 and 180 minutes")

        # Validate service type
        if session_data.get('service_type'):
            valid_types = [e.value for e in ServiceType]
            if session_data['service_type'] not in valid_types:
                errors.append(f"Service type must be one of: {', '.join(valid_types)}")

        # Validate session date
        if session_data.get('session_date'):
            try:
                if isinstance(session_data['session_date'], str):
                    datetime.fromisoformat(session_data['session_date'].replace('Z', '+00:00'))
                elif isinstance(session_data['session_date'], datetime):
                    pass  # Already a datetime object
                else:
                    errors.append("Session date must be a valid date")
            except (ValueError, TypeError):
                errors.append("Session date must be a valid date")

        return errors

    def get_sessions_by_date_range(
        self,
        clinic_id: str,
        start_date: datetime,
        end_date: datetime,
        doctor_id: str = None,
    ):
        """Get sessions within a date range"""
        query = self.db.query(SessionModel).filter(
            SessionModel.clinic_id == clinic_id,
            SessionModel.session_date >= start_date,
            SessionModel.session_date <= end_date,
        )

        if doctor_id:
            query = query.filter(SessionModel.doctor_id == doctor_id)

        return query.order_by(SessionModel.session_date).all()

    def get_pre_auth_info(self, patient_id: str, service_type: str, clinic_id: str):
        """Get pre-authorization info for a patient and service type"""
        try:
            service_type_enum = ServiceType(service_type)
        except ValueError:
            return None  # Invalid service type

        pre_auth = (
            self.db.query(PreAuthorization)
            .filter(
                PreAuthorization.patient_id == patient_id,
                PreAuthorization.clinic_id == clinic_id,
                PreAuthorization.service_type == service_type_enum,
                PreAuthorization.is_active == True,
            )
            .first()
        )

        if not pre_auth:
            return None

        return {
            "auth_number": pre_auth.auth_number,
            "approved_sessions": pre_auth.approved_sessions,
            "used_sessions": pre_auth.used_sessions,
            "remaining_sessions": pre_auth.approved_sessions - pre_auth.used_sessions,
            "start_date": pre_auth.start_date,
            "end_date": pre_auth.end_date,
            "payer_name": pre_auth.payer_name,
            "notes": pre_auth.notes,
            "is_expired": (
                datetime.now().date() > datetime.fromisoformat(pre_auth.end_date).date()
                if pre_auth.end_date
                else False
            ),
        }

    def suggest_cpt_codes(
        self,
        duration: int,
        service_type: str,
        is_telehealth: bool,
        assessment: str = None,
        diagnosis: str = None,
    ):
        """Suggest CPT codes based on session details"""
        suggestions = []

        # Basic CPT code mapping based on duration and service type
        cpt_mapping = {
            "INDIVIDUAL_THERAPY": {
                16: {
                    "code": "90832",
                    "description": "Psychotherapy, 30 minutes",
                    "min_duration": 16,
                    "max_duration": 37,
                },
                38: {
                    "code": "90834",
                    "description": "Psychotherapy, 45 minutes",
                    "min_duration": 38,
                    "max_duration": 52,
                },
                53: {
                    "code": "90837",
                    "description": "Psychotherapy, 60 minutes",
                    "min_duration": 53,
                    "max_duration": 999,
                },
            },
            "group_therapy": {
                16: {
                    "code": "90853",
                    "description": "Group psychotherapy",
                    "min_duration": 16,
                    "max_duration": 999,
                }
            },
            "family_therapy": {
                16: {
                    "code": "90847",
                    "description": "Family psychotherapy",
                    "min_duration": 16,
                    "max_duration": 999,
                }
            },
            "psychological_testing": {
                16: {
                    "code": "96116",
                    "description": "Neurobehavioral status exam",
                    "min_duration": 16,
                    "max_duration": 999,
                }
            },
        }

        # Get service type mapping
        service_mapping = cpt_mapping.get(service_type, {})

        # Find appropriate CPT code based on duration
        for threshold, code_info in service_mapping.items():
            if (
                duration >= code_info["min_duration"]
                and duration <= code_info["max_duration"]
            ):
                suggestion = {
                    "code": code_info["code"],
                    "description": code_info["description"],
                    "duration_range": f"{code_info['min_duration']}-{code_info['max_duration']} minutes",
                    "confidence": "high" if duration >= threshold else "medium",
                }

                # Add telehealth modifier if applicable
                if is_telehealth:
                    suggestion["modifiers"] = ["95"]  # Telehealth modifier
                    suggestion["description"] += " (Telehealth)"

                suggestions.append(suggestion)

        # Sort by confidence and duration match
        suggestions.sort(
            key=lambda x: (
                x["confidence"] == "high",
                duration >= int(x["duration_range"].split("-")[0]),
            )
        )

        return suggestions
