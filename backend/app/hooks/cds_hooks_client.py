"""
CDS Hooks 2.0 Client - For Coverage Requirements Discovery (CRD)

Reference: https://cds-hooks.org/specification/current/
"""
import requests
from typing import Dict, List, Optional
from datetime import datetime


class CDSHooksClient:
    """Client for CDS Hooks 2.0 specification"""
    
    def __init__(self, endpoint_url: str, timeout: int = 30):
        """
        Initialize CDS Hooks client
        
        Args:
            endpoint_url: Base URL of CDS Hooks service
            timeout: Request timeout in seconds
        """
        self.endpoint_url = endpoint_url.rstrip('/')
        self.timeout = timeout
    
    def call_hook(
        self,
        hook_name: str,
        context: Dict,
        fhir_server: Optional[str] = None,
        fhir_authorization: Optional[Dict] = None,
        headers: Optional[Dict] = None
    ) -> Dict:
        """
        Call a CDS Hook
        
        Args:
            hook_name: Name of the hook (e.g., 'appointment-book')
            context: Hook-specific context data
            fhir_server: FHIR server base URL
            fhir_authorization: FHIR authorization details
            headers: Additional HTTP headers (e.g., Authorization)
            
        Returns:
            CDS Hooks response with cards
            
        Raises:
            requests.exceptions.RequestException: On network errors
        """
        # Build request payload according to CDS Hooks spec
        payload = {
            "hookInstance": datetime.utcnow().isoformat() + "Z",
            "hook": hook_name,
            "context": context,
        }
        
        if fhir_server:
            payload["fhirServer"] = fhir_server
        
        if fhir_authorization:
            payload["fhirAuthorization"] = fhir_authorization
        
        # Default headers
        request_headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        if headers:
            request_headers.update(headers)
        
        # POST to CDS service
        # Note: endpoint_url should be like https://example.com/fhir/cds-services
        # So we append hook_name directly
        url = f"{self.endpoint_url}/{hook_name}"
        
        response = requests.post(
            url,
            json=payload,
            headers=request_headers,
            timeout=self.timeout
        )
        
        response.raise_for_status()
        return response.json()
    
    def parse_cards(self, response: Dict) -> List[Dict]:
        """
        Extract cards from CDS Hooks response
        
        Args:
            response: Full CDS Hooks response
            
        Returns:
            List of card objects
        """
        return response.get("cards", [])
    
    def has_pa_requirement(self, cards: List[Dict]) -> bool:
        """
        Check if any card indicates prior authorization required
        
        Args:
            cards: List of CDS Hook cards
            
        Returns:
            True if PA is required
        """
        for card in cards:
            # Check card indicator and summary for PA requirements
            indicator = card.get("indicator", "")
            summary = card.get("summary", "").lower()
            detail = card.get("detail", "").lower()
            
            # Look for PA-related keywords
            if indicator in ["warning", "critical"]:
                if "prior auth" in summary or "authorization" in summary:
                    return True
                if "prior auth" in detail or "authorization" in detail:
                    return True
        
        return False
    
    def extract_pa_details(self, cards: List[Dict]) -> Optional[str]:
        """
        Extract prior authorization requirement details from cards
        
        Args:
            cards: List of CDS Hook cards
            
        Returns:
            PA requirement details or None
        """
        for card in cards:
            summary = card.get("summary", "")
            detail = card.get("detail", "")
            
            if "prior auth" in summary.lower() or "authorization" in summary.lower():
                return detail or summary
        
        return None

