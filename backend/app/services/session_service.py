"""
Session service with business logic
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from app.repositories.session_repository import SessionRepository
from app.models.database_models import Session as SessionModel, ServiceType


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
        
        # Validate service_type
        try:
            session_data['service_type'] = ServiceType(session_data['service_type'])
        except ValueError:
            raise ValueError(f"Invalid service_type: {session_data['service_type']}")
        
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
