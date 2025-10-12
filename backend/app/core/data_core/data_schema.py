"""
Data Schema - Common data schemas and validation rules
"""
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, validator


class ClaimStatus(str, Enum):
    """Claim status enumeration"""
    SUBMITTED = "submitted"
    APPROVED = "approved"
    DENIED = "denied"
    PENDING = "pending"


class UserRole(str, Enum):
    """User role enumeration"""
    ADMIN = "admin"
    DOCTOR = "doctor"
    BILLER = "biller"


class InsuranceType(str, Enum):
    """Insurance type values matching CMS-1500 field 1"""

    MEDICARE = "MEDICARE"
    MEDICAID = "MEDICAID"
    TRICARE = "TRICARE"
    CHAMPVA = "CHAMPVA"
    GROUP_HEALTH_PLAN = "GROUP_HEALTH_PLAN"
    FECA_BLK_LUNG = "FECA_BLK_LUNG"
    OTHER = "OTHER"


class Demographics(BaseModel):
    """Patient demographic information"""
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    date_of_birth: str = Field(..., description="YYYY-MM-DD format")
    gender: str = Field(..., pattern="^(M|F|O|U)$")
    phone: Optional[str] = Field(None, max_length=30)
    email: Optional[str] = Field(None)
    address: Optional[str] = Field(None, max_length=500)
    city: Optional[str] = Field(None, max_length=100)
    state: str = Field(..., min_length=2, max_length=2)
    zip_code: Optional[str] = Field(None)

    @validator("phone")
    def validate_phone(cls, v):
        """Validate phone number format if provided - validation disabled for now"""
        # Phone validation disabled - accept any format
        return v

    @validator("email")
    def validate_email(cls, v):
        """Validate email format if provided"""
        if v and v.strip():  # Only validate if not empty
            import re

            if not re.match(r"^[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,}$", v):
                raise ValueError("Invalid email format")
        return v

    @validator("zip_code")
    def validate_zip_code(cls, v):
        """Validate zip code format if provided"""
        if v and v.strip():  # Only validate if not empty
            import re

            if not re.match(r"^\d{5}(-\d{4})?$", v):
                raise ValueError("Zip code must be 5 digits or 5+4 format (12345-6789)")
        return v

    @validator('state')
    def validate_state(cls, v):
        """Validate US state code"""
        valid_states = {
            'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
            'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
            'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
            'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
            'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY'
        }
        if v.upper() not in valid_states:
            raise ValueError('Invalid US state code')
        return v.upper()


class InsuranceInfo(BaseModel):
    """Insurance information"""
    insurance_name: str = Field(..., min_length=1, max_length=200)
    insurance_type: Optional[InsuranceType] = Field(
        None, description="Type of insurance"
    )
    policy_number: str = Field(..., min_length=1, max_length=50)
    group_number: Optional[str] = Field(None, max_length=50)
    subscriber_id: str = Field(..., min_length=1, max_length=50)
    relationship_to_subscriber: str = Field(..., pattern="^(self|spouse|child|other)$")
    effective_date: str = Field(..., description="YYYY-MM-DD format")
    expiration_date: Optional[str] = Field(None, description="YYYY-MM-DD format")
    # Extended fields for CMS-1500
    insured_name: Optional[str] = Field(
        None, description="Name of insured person (SAME if same as patient)"
    )
    insured_dob: Optional[str] = Field(None, description="Insured date of birth")
    insured_sex: Optional[str] = Field(
        None, pattern="^(M|F|O)?$", description="Insured sex"
    )
    insured_address: Optional[str] = Field(
        None, description="Insured address (SAME if same as patient)"
    )
    payer_id: Optional[str] = Field(
        None, description="Reference to payer configuration"
    )


class PreAuthorization(BaseModel):
    """Pre-authorization information"""
    auth_number: str = Field(..., min_length=1, max_length=50)
    service_type: str = Field(..., min_length=1, max_length=100)
    approved_sessions: int = Field(..., ge=0)
    used_sessions: int = Field(0, ge=0)
    start_date: str = Field(..., description="YYYY-MM-DD format")
    end_date: str = Field(..., description="YYYY-MM-DD format")
    is_active: bool = Field(True)
    
    @validator('used_sessions')
    def validate_used_sessions(cls, v, values):
        """Validate used sessions don't exceed approved"""
        if 'approved_sessions' in values and v > values['approved_sessions']:
            raise ValueError('Used sessions cannot exceed approved sessions')
        return v
