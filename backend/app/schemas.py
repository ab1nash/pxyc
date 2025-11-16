"""
Base schemas for API request/response models
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class PatientBase(BaseModel):
    """Base schema for Patient"""
    pass


class SessionBase(BaseModel):
    """Base schema for Session"""
    pass


class ClaimBase(BaseModel):
    """Base schema for Claim"""
    pass


class PatientCreate(BaseModel):
    """Schema for creating a patient"""
    pass


class SessionCreate(BaseModel):
    """Schema for creating a session"""
    pass

