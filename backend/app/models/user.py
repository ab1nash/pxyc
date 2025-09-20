"""
User Model
"""
from typing import Optional
from pydantic import Field, EmailStr

from app.core.data_core.base_model import BaseDataModel
from app.core.data_core.data_schema import UserRole


class User(BaseDataModel):
    """
    User data model for doctors, admins, and billers
    """
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr = Field(...)
    full_name: str = Field(..., min_length=1, max_length=200)
    role: UserRole = Field(...)
    is_active: bool = Field(default=True)
    hashed_password: str = Field(...)
    phone: Optional[str] = Field(None, regex="^\\+?1?\\d{9,15}$")
    license_number: Optional[str] = Field(None, description="Medical license number")
    specialization: Optional[str] = Field(None, description="Medical specialization")
    
    def validate_data(self) -> bool:
        """Validate user data"""
        # Username validation
        if not self.username or len(self.username.strip()) < 3:
            return False
        
        # Email validation (handled by EmailStr)
        if not self.email:
            return False
        
        # Full name validation
        if not self.full_name or len(self.full_name.strip()) < 1:
            return False
        
        # Role validation
        if not self.role:
            return False
        
        # Password validation
        if not self.hashed_password or len(self.hashed_password) < 10:
            return False
        
        return True
    
    def to_dict(self) -> dict:
        """Convert to dictionary (excluding sensitive data)"""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "clinic_id": self.clinic_id,
            "username": self.username,
            "email": self.email,
            "full_name": self.full_name,
            "role": self.role.value,
            "is_active": self.is_active,
            "phone": self.phone,
            "license_number": self.license_number,
            "specialization": self.specialization
        }
    
    def is_admin(self) -> bool:
        """Check if user is admin"""
        return self.role == UserRole.ADMIN
    
    def is_doctor(self) -> bool:
        """Check if user is doctor"""
        return self.role == UserRole.DOCTOR
    
    def is_biller(self) -> bool:
        """Check if user is biller"""
        return self.role == UserRole.BILLER
    
    def can_access_patient_data(self) -> bool:
        """Check if user can access patient data"""
        return self.role in [UserRole.ADMIN, UserRole.DOCTOR, UserRole.BILLER]
    
    def can_modify_claims(self) -> bool:
        """Check if user can modify claims"""
        return self.role in [UserRole.ADMIN, UserRole.BILLER]
