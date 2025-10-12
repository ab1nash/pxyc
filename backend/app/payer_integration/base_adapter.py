"""
Base Adapter - Abstract base class for all payer integration adapters
"""
from abc import ABC, abstractmethod
from app.models.canonical_claim import CanonicalClaimModel


class PayerIntegrationAdapter(ABC):
    """
    Abstract base class for all payer integration adapters.
    
    Each adapter transforms a CanonicalClaimModel into a specific output format
    (PDF, EDI 837P, payer-specific API payload, etc.)
    """
    
    @abstractmethod
    def generate(self, canonical_claim: CanonicalClaimModel) -> bytes:
        """
        Generate claim output from CanonicalClaimModel
        
        Args:
            canonical_claim: The canonical claim model to transform
            
        Returns:
            Bytes representing the generated claim file/data
            
        Raises:
            ValueError: If claim validation fails
            Exception: If generation fails
        """
        pass
    
    def validate_claim(self, canonical_claim: CanonicalClaimModel) -> bool:
        """
        Validate claim before generation (optional override)
        
        Args:
            canonical_claim: The claim to validate
            
        Returns:
            True if valid, False otherwise
        """
        return len(canonical_claim.validation_errors) == 0
    
    def log(self, message: str, level: str = "INFO"):
        """Helper method for logging"""
        print(f"[{level}] {self.__class__.__name__}: {message}")

