"""
Base Data Model - Abstract base class for all data entities
"""
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class BaseDataModel(BaseModel, ABC):
    """
    Abstract base class for all data models in the system.
    Provides common fields and methods for data entities.
    """
    
    id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    clinic_id: str = Field(..., description="Multi-tenancy support")
    
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
    
    @abstractmethod
    def validate_data(self) -> bool:
        """Validate the data according to business rules"""
        pass
    
    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary"""
        pass
    
    def update_timestamp(self):
        """Update the updated_at timestamp"""
        self.updated_at = datetime.utcnow()
