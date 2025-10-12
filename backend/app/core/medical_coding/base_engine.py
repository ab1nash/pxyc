"""
Base Engine - Abstract base class for all coding engines
"""
from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseEngine(ABC):
    """
    Abstract base class for all medical coding engines.
    
    Each engine processes a specific aspect of medical coding
    (diagnosis, procedure, provider info, etc.)
    """
    
    def __init__(self, clinic_id: str):
        """
        Initialize engine with clinic context
        
        Args:
            clinic_id: Clinic identifier for multi-tenant data access
        """
        self.clinic_id = clinic_id
    
    @abstractmethod
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process the coding context and return enriched data
        
        Args:
            context: Dictionary containing input data for processing
            
        Returns:
            Dictionary with processed/enriched data
        """
        pass
    
    def validate(self, data: Dict[str, Any]) -> bool:
        """
        Validate processed data (optional override)
        
        Args:
            data: Data to validate
            
        Returns:
            True if valid, False otherwise
        """
        return True
    
    def log(self, message: str, level: str = "INFO"):
        """Helper method for logging"""
        # Can integrate with app logging_core later
        print(f"[{level}] {self.__class__.__name__}: {message}")

