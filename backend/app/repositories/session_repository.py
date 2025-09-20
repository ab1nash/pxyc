"""
Session repository with specialized operations
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from datetime import datetime, timedelta

from .base_repository import BaseRepository
from app.models.database_models import Session as SessionModel, Patient, User


class SessionRepository(BaseRepository[SessionModel]):
    """Session repository with specialized operations"""
    
    def __init__(self, db: Session):
        super().__init__(db, SessionModel)
    
    def get_sessions_by_patient(
        self, 
        patient_id: str, 
        clinic_id: str, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[SessionModel]:
        """Get sessions for a specific patient"""
        return self.db.query(SessionModel).filter(
            and_(
                SessionModel.patient_id == patient_id,
                SessionModel.clinic_id == clinic_id
            )
        ).order_by(desc(SessionModel.session_date)).offset(skip).limit(limit).all()
    
    def get_sessions_by_doctor(
        self, 
        doctor_id: str, 
        clinic_id: str, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[SessionModel]:
        """Get sessions for a specific doctor"""
        return self.db.query(SessionModel).filter(
            and_(
                SessionModel.doctor_id == doctor_id,
                SessionModel.clinic_id == clinic_id
            )
        ).order_by(desc(SessionModel.session_date)).offset(skip).limit(limit).all()
    
    def get_sessions_by_date_range(
        self, 
        clinic_id: str, 
        start_date: datetime, 
        end_date: datetime,
        skip: int = 0,
        limit: int = 100
    ) -> List[SessionModel]:
        """Get sessions within a date range"""
        return self.db.query(SessionModel).filter(
            and_(
                SessionModel.clinic_id == clinic_id,
                SessionModel.session_date >= start_date,
                SessionModel.session_date <= end_date
            )
        ).order_by(desc(SessionModel.session_date)).offset(skip).limit(limit).all()
    
    def get_uncoded_sessions(self, clinic_id: str) -> List[SessionModel]:
        """Get sessions that haven't been coded yet"""
        return self.db.query(SessionModel).filter(
            and_(
                SessionModel.clinic_id == clinic_id,
                SessionModel.is_coded == False
            )
        ).order_by(SessionModel.session_date).all()
    
    def get_sessions_ready_for_claim(self, clinic_id: str) -> List[SessionModel]:
        """Get sessions ready for claim generation"""
        return self.db.query(SessionModel).filter(
            and_(
                SessionModel.clinic_id == clinic_id,
                SessionModel.is_ready_for_claim == True
            )
        ).order_by(SessionModel.session_date).all()
    
    def get_telehealth_sessions(
        self, 
        clinic_id: str, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[SessionModel]:
        """Get telehealth sessions"""
        return self.db.query(SessionModel).filter(
            and_(
                SessionModel.clinic_id == clinic_id,
                SessionModel.is_telehealth == True
            )
        ).order_by(desc(SessionModel.session_date)).offset(skip).limit(limit).all()
    
    def get_sessions_by_duration(
        self, 
        clinic_id: str, 
        min_duration: int, 
        max_duration: int
    ) -> List[SessionModel]:
        """Get sessions within duration range"""
        return self.db.query(SessionModel).filter(
            and_(
                SessionModel.clinic_id == clinic_id,
                SessionModel.duration >= min_duration,
                SessionModel.duration <= max_duration
            )
        ).all()
    
    def suggest_cpt_code(self, duration: int) -> str:
        """Suggest CPT code based on session duration (manual logic)"""
        if duration <= 37:
            return "90832"  # 16-37 minutes
        elif duration <= 52:
            return "90834"  # 38-52 minutes
        elif duration <= 89:
            return "90837"  # 53-89 minutes
        else:
            return "90837"  # Default to 60-minute code for longer sessions
    
    def update_session_coding(
        self, 
        session_id: str, 
        clinic_id: str, 
        coding_data: Dict[str, Any]
    ) -> Optional[SessionModel]:
        """Update session with coding information"""
        session = self.get(session_id, clinic_id)
        if not session:
            return None
        
        # Update coding fields
        if 'cpt_code' in coding_data:
            session.cpt_code = coding_data['cpt_code']
            session.cpt_code_manual = coding_data.get('cpt_code_manual', False)
        
        if 'dsm_codes' in coding_data:
            session.dsm_codes = coding_data['dsm_codes']
        
        if 'icd_codes' in coding_data:
            session.icd_codes = coding_data['icd_codes']
        
        if 'modifiers' in coding_data:
            session.modifiers = coding_data['modifiers']
        
        # Update status
        session.is_coded = coding_data.get('is_coded', True)
        session.is_ready_for_claim = coding_data.get('is_ready_for_claim', True)
        
        self.db.commit()
        self.db.refresh(session)
        return session
    
    def get_session_statistics(self, clinic_id: str) -> Dict[str, Any]:
        """Get session statistics for dashboard"""
        total_sessions = self.count(clinic_id)
        
        uncoded_sessions = self.db.query(SessionModel).filter(
            and_(
                SessionModel.clinic_id == clinic_id,
                SessionModel.is_coded == False
            )
        ).count()
        
        ready_for_claim = self.db.query(SessionModel).filter(
            and_(
                SessionModel.clinic_id == clinic_id,
                SessionModel.is_ready_for_claim == True
            )
        ).count()
        
        telehealth_sessions = self.db.query(SessionModel).filter(
            and_(
                SessionModel.clinic_id == clinic_id,
                SessionModel.is_telehealth == True
            )
        ).count()
        
        # Get sessions by duration
        sessions_30_min = self.get_sessions_by_duration(clinic_id, 16, 37)
        sessions_45_min = self.get_sessions_by_duration(clinic_id, 38, 52)
        sessions_60_min = self.get_sessions_by_duration(clinic_id, 53, 89)
        
        return {
            "total_sessions": total_sessions,
            "uncoded_sessions": uncoded_sessions,
            "ready_for_claim": ready_for_claim,
            "telehealth_sessions": telehealth_sessions,
            "sessions_by_duration": {
                "30_min": len(sessions_30_min),
                "45_min": len(sessions_45_min),
                "60_min": len(sessions_60_min)
            }
        }
    
    def get_recent_sessions(
        self, 
        clinic_id: str, 
        days: int = 7, 
        limit: int = 10
    ) -> List[SessionModel]:
        """Get recent sessions for dashboard"""
        cutoff_date = datetime.now() - timedelta(days=days)
        
        return self.db.query(SessionModel).filter(
            and_(
                SessionModel.clinic_id == clinic_id,
                SessionModel.session_date >= cutoff_date
            )
        ).order_by(desc(SessionModel.session_date)).limit(limit).all()
