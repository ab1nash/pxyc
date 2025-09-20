"""
Data Interface - Abstract interface for data operations
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Type, TypeVar

from .base_model import BaseDataModel

T = TypeVar('T', bound=BaseDataModel)


class DataInterface(ABC):
    """
    Abstract interface for data operations.
    All data implementations must inherit from this.
    """
    
    @abstractmethod
    async def create(self, model: T) -> T:
        """Create a new data entity"""
        pass
    
    @abstractmethod
    async def get_by_id(self, model_class: Type[T], entity_id: str, clinic_id: str) -> Optional[T]:
        """Get entity by ID with clinic isolation"""
        pass
    
    @abstractmethod
    async def get_all(self, model_class: Type[T], clinic_id: str, skip: int = 0, limit: int = 100) -> List[T]:
        """Get all entities for a clinic with pagination"""
        pass
    
    @abstractmethod
    async def update(self, model: T) -> T:
        """Update an existing entity"""
        pass
    
    @abstractmethod
    async def delete(self, model_class: Type[T], entity_id: str, clinic_id: str) -> bool:
        """Delete an entity by ID"""
        pass
    
    @abstractmethod
    async def search(self, model_class: Type[T], clinic_id: str, filters: Dict[str, Any]) -> List[T]:
        """Search entities with filters"""
        pass
