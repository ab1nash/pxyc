"""
AI Interface - Abstract interface for AI operations
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional


class AIInterface(ABC):
    """
    Abstract interface for AI operations.
    All AI implementations must inherit from this.
    """
    
    @abstractmethod
    async def extract_medical_codes(self, clinical_notes: str) -> Dict[str, List[str]]:
        """
        Extract medical codes from clinical notes
        Returns: {"cpt_codes": [...], "dsm_codes": [...], "icd_codes": [...]}
        """
        pass
    
    @abstractmethod
    async def suggest_modifiers(self, session_data: Dict[str, Any]) -> List[str]:
        """
        Suggest medical modifiers based on session data
        """
        pass
    
    @abstractmethod
    async def analyze_pre_auth_requirements(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze pre-authorization requirements for a patient
        """
        pass
    
    @abstractmethod
    async def extract_state_rules(self, state: str, website_url: str) -> Dict[str, Any]:
        """
        Extract state-specific rules from a website
        """
        pass
    
    @abstractmethod
    async def validate_claim_compliance(self, claim_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate claim compliance with state and payer rules
        """
        pass
