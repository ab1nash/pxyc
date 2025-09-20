"""
Patient repository with specialized operations
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime, timedelta

from .base_repository import BaseRepository
from app.models.database_models import Patient, PreAuthorization


class PatientRepository(BaseRepository[Patient]):
    """Patient repository with specialized operations"""
    
    def __init__(self, db: Session):
        super().__init__(db, Patient)
    
    def get_by_name(self, clinic_id: str, first_name: str, last_name: str) -> Optional[Patient]:
        """Get patient by name"""
        return self.db.query(Patient).filter(
            and_(
                Patient.clinic_id == clinic_id,
                Patient.first_name.ilike(f"%{first_name}%"),
                Patient.last_name.ilike(f"%{last_name}%")
            )
        ).first()
    
    def search_patients(
        self, 
        clinic_id: str, 
        search_term: str, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Patient]:
        """Search patients by name, phone, or email"""
        return self.search(
            clinic_id=clinic_id,
            search_term=search_term,
            search_fields=["first_name", "last_name", "phone", "email"],
            skip=skip,
            limit=limit
        )
    
    def get_patients_with_expiring_pre_auths(
        self, 
        clinic_id: str, 
        days_ahead: int = 30
    ) -> List[Patient]:
        """Get patients with pre-authorizations expiring soon"""
        cutoff_date = datetime.now().date() + timedelta(days=days_ahead)
        
        return self.db.query(Patient).join(PreAuthorization).filter(
            and_(
                Patient.clinic_id == clinic_id,
                PreAuthorization.is_active == True,
                PreAuthorization.end_date <= cutoff_date.strftime("%Y-%m-%d")
            )
        ).distinct().all()
    
    def get_patients_by_insurance(
        self, 
        clinic_id: str, 
        insurance_name: str
    ) -> List[Patient]:
        """Get patients by insurance provider"""
        return self.db.query(Patient).filter(
            and_(
                Patient.clinic_id == clinic_id,
                Patient.insurance_name.ilike(f"%{insurance_name}%")
            )
        ).all()
    
    def get_patients_by_state(self, clinic_id: str, state: str) -> List[Patient]:
        """Get patients by state"""
        return self.db.query(Patient).filter(
            and_(
                Patient.clinic_id == clinic_id,
                Patient.state == state.upper()
            )
        ).all()
    
    def add_pre_authorization(
        self, 
        patient_id: str, 
        clinic_id: str, 
        pre_auth_data: Dict[str, Any]
    ) -> Optional[PreAuthorization]:
        """Add pre-authorization to patient"""
        patient = self.get(patient_id, clinic_id)
        if not patient:
            return None
        
        pre_auth = PreAuthorization(
            patient_id=patient_id,
            clinic_id=clinic_id,
            **pre_auth_data
        )
        
        self.db.add(pre_auth)
        self.db.commit()
        self.db.refresh(pre_auth)
        return pre_auth
    
    def get_patient_pre_auths(
        self, 
        patient_id: str, 
        clinic_id: str, 
        active_only: bool = True
    ) -> List[PreAuthorization]:
        """Get patient's pre-authorizations"""
        query = self.db.query(PreAuthorization).filter(
            and_(
                PreAuthorization.patient_id == patient_id,
                PreAuthorization.clinic_id == clinic_id
            )
        )
        
        if active_only:
            query = query.filter(PreAuthorization.is_active == True)
        
        return query.all()
    
    def update_pre_authorization(
        self, 
        pre_auth_id: str, 
        clinic_id: str, 
        update_data: Dict[str, Any]
    ) -> Optional[PreAuthorization]:
        """Update pre-authorization"""
        pre_auth = self.db.query(PreAuthorization).filter(
            and_(
                PreAuthorization.id == pre_auth_id,
                PreAuthorization.clinic_id == clinic_id
            )
        ).first()
        
        if not pre_auth:
            return None
        
        for key, value in update_data.items():
            if hasattr(pre_auth, key):
                setattr(pre_auth, key, value)
        
        self.db.commit()
        self.db.refresh(pre_auth)
        return pre_auth
    
    def get_patient_statistics(self, clinic_id: str) -> Dict[str, Any]:
        """Get patient statistics for dashboard"""
        total_patients = self.count(clinic_id)
        
        patients_with_pre_auths = self.db.query(Patient).join(PreAuthorization).filter(
            and_(
                Patient.clinic_id == clinic_id,
                PreAuthorization.is_active == True
            )
        ).distinct().count()
        
        expiring_pre_auths = len(self.get_patients_with_expiring_pre_auths(clinic_id, 30))
        
        return {
            "total_patients": total_patients,
            "patients_with_pre_auths": patients_with_pre_auths,
            "expiring_pre_auths": expiring_pre_auths,
            "patients_without_pre_auths": total_patients - patients_with_pre_auths
        }
