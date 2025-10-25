"""
Organization Model - For clinics, hospitals, and healthcare facilities
"""
from sqlalchemy import Column, String, Boolean, JSON
from app.database import Base


class Organization(Base):
    """Healthcare organization/facility"""
    __tablename__ = "organizations"
    
    id = Column(String, primary_key=True)
    clinic_id = Column(String, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    npi = Column(String(10), nullable=False, unique=True, index=True)  # National Provider Identifier
    tax_id = Column(String(20), nullable=True)  # EIN/Tax ID
    
    # Address
    address_street = Column(String(500), nullable=True)
    address_city = Column(String(100), nullable=True)
    address_state = Column(String(2), nullable=True)
    address_zip = Column(String(10), nullable=True)
    
    # Contact
    phone = Column(String(30), nullable=True)
    email = Column(String(200), nullable=True)
    fax = Column(String(30), nullable=True)
    
    # Organization type
    organization_type = Column(String(50), nullable=True)  # clinic, hospital, etc.
    
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<Organization {self.name} (NPI: {self.npi})>"
    
    def to_dict(self):
        return {
            "id": self.id,
            "clinic_id": self.clinic_id,
            "name": self.name,
            "npi": self.npi,
            "tax_id": self.tax_id,
            "address": {
                "street": self.address_street,
                "city": self.address_city,
                "state": self.address_state,
                "zip": self.address_zip,
            },
            "phone": self.phone,
            "email": self.email,
            "fax": self.fax,
            "organization_type": self.organization_type,
            "is_active": self.is_active,
        }

