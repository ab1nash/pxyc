"""
Provider Model - For healthcare practitioners (doctors, therapists, etc.)
"""
from sqlalchemy import Column, String, ForeignKey, Boolean
from app.database import Base


class Provider(Base):
    """Healthcare provider/practitioner"""
    __tablename__ = "providers"
    
    id = Column(String, primary_key=True)
    clinic_id = Column(String, nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=True)  # Link to user account
    
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    middle_name = Column(String(100), nullable=True)
    
    npi = Column(String(10), nullable=False, unique=True, index=True)  # National Provider Identifier
    taxonomy_code = Column(String(20), nullable=True)  # Provider taxonomy
    specialization = Column(String(200), nullable=True)
    
    license_number = Column(String(50), nullable=True)
    license_state = Column(String(2), nullable=True)
    
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<Provider {self.first_name} {self.last_name} (NPI: {self.npi})>"
    
    def get_full_name(self):
        """Get provider's full name"""
        if self.middle_name:
            return f"{self.first_name} {self.middle_name} {self.last_name}"
        return f"{self.first_name} {self.last_name}"
    
    def to_dict(self):
        return {
            "id": self.id,
            "clinic_id": self.clinic_id,
            "user_id": self.user_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "middle_name": self.middle_name,
            "npi": self.npi,
            "taxonomy_code": self.taxonomy_code,
            "specialization": self.specialization,
            "license_number": self.license_number,
            "license_state": self.license_state,
            "is_active": self.is_active,
        }

