"""
VisitType Model - Maps service types to CPT codes
"""
from sqlalchemy import Column, String, Boolean, Integer
from app.database import Base


class VisitType(Base):
    """Service type to CPT code mapping"""
    __tablename__ = "visit_types"
    
    id = Column(String, primary_key=True)
    name = Column(String(200), nullable=False)  # e.g., "Psychotherapy, 45 minutes"
    cpt_code = Column(String(10), nullable=False)  # e.g., "90834"
    description = Column(String(500), nullable=True)
    duration_minutes = Column(Integer, nullable=True)  # Typical duration
    requires_pre_auth = Column(Boolean, default=False)  # Does this service typically require PA?
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<VisitType {self.name} ({self.cpt_code})>"
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "cpt_code": self.cpt_code,
            "description": self.description,
            "duration_minutes": self.duration_minutes,
            "requires_pre_auth": self.requires_pre_auth,
            "is_active": self.is_active,
        }
