"""
Prior Authorization Model - Tracks PA requests and responses
"""
from sqlalchemy import Column, String, Integer, DateTime, Date, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.database import Base


class PriorAuthorization(Base):
    """Prior Authorization record tracking Da Vinci workflow"""
    __tablename__ = "prior_authorizations"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    clinic_id = Column(String, nullable=False, index=True)
    
    # References
    patient_id = Column(String, nullable=False, index=True)
    appointment_id = Column(String, ForeignKey("sessions.id"), nullable=True)  # Link to session
    payer_id = Column(String, ForeignKey("payers.id"), nullable=False)
    
    # Status tracking
    status = Column(String(50), nullable=False, default="draft")  
    # Values: draft, discovery, documentation, submitted, pended, approved, denied, error
    
    # Payer information
    payer_request_id = Column(String(100), nullable=True)  # ID from payer
    authorization_number = Column(String(100), nullable=True)  # ClaimResponse.preAuthRef
    
    # Service details
    service_type = Column(String(200), nullable=True)
    cpt_code = Column(String(10), nullable=True)
    approved_units = Column(Integer, nullable=True)  # Approved sessions/units
    used_units = Column(Integer, default=0)
    
    # Dates
    decision_date = Column(DateTime, nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Denial/Error info
    denial_reason = Column(Text, nullable=True)
    
    # FHIR Bundle storage (for audit/debugging)
    fhir_request_bundle = Column(JSON, nullable=True)  # PAS Request Bundle
    fhir_response_bundle = Column(JSON, nullable=True)  # ClaimResponse Bundle
    
    def __repr__(self):
        return f"<PriorAuthorization {self.id} ({self.status})>"
    
    def is_active(self) -> bool:
        """Check if authorization is currently active"""
        if self.status != "approved":
            return False
        if not self.end_date:
            return True
        return self.end_date >= datetime.utcnow().date()
    
    def has_units_remaining(self) -> bool:
        """Check if there are approved units remaining"""
        if not self.approved_units:
            return False
        return self.used_units < self.approved_units
    
    def to_dict(self):
        return {
            "id": self.id,
            "clinic_id": self.clinic_id,
            "patient_id": self.patient_id,
            "appointment_id": self.appointment_id,
            "payer_id": self.payer_id,
            "status": self.status,
            "payer_request_id": self.payer_request_id,
            "authorization_number": self.authorization_number,
            "service_type": self.service_type,
            "cpt_code": self.cpt_code,
            "approved_units": self.approved_units,
            "used_units": self.used_units,
            "decision_date": self.decision_date.isoformat() if self.decision_date else None,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "denial_reason": self.denial_reason,
            "is_active": self.is_active(),
            "has_units_remaining": self.has_units_remaining(),
        }

