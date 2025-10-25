"""
SMART on FHIR Backend Services Authentication
Implements OAuth 2.0 Client Credentials flow per SMART Backend Services spec
"""
import os
import time
import requests
from typing import Optional, Dict
from datetime import datetime, timedelta


class SMARTAuthClient:
    """
    OAuth 2.0 Client Credentials flow for payer FHIR endpoints
    
    Per CMS-0057-F: Automated PA requires secure authentication to payer systems
    Uses client credentials stored in environment variables
    """
    
    def __init__(self, payer_auth_url: str, client_id: str, client_secret: str):
        self.auth_url = payer_auth_url
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token: Optional[str] = None
        self.token_expiry: Optional[datetime] = None
        
    def get_access_token(self) -> str:
        """
        Get valid access token, refreshing if expired
        
        Returns:
            Valid access token string
            
        Raises:
            requests.HTTPError: If token acquisition fails
        """
        # Return cached token if still valid
        if self.access_token and self.token_expiry:
            if datetime.now() < self.token_expiry:
                return self.access_token
        
        # Acquire new token
        return self._acquire_token()
    
    def _acquire_token(self) -> str:
        """
        Request new access token from payer auth server
        
        POST to token endpoint with client credentials
        """
        payload = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'scope': 'system/*.read system/*.write'  # SMART scopes for PA submission
        }
        
        response = requests.post(
            self.auth_url,
            data=payload,
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            timeout=30
        )
        response.raise_for_status()
        
        token_data = response.json()
        self.access_token = token_data['access_token']
        
        # Set expiry with 5-minute buffer
        expires_in = token_data.get('expires_in', 3600)
        self.token_expiry = datetime.now() + timedelta(seconds=expires_in - 300)
        
        return self.access_token
    
    def get_headers(self) -> Dict[str, str]:
        """
        Get HTTP headers with valid bearer token
        
        Returns:
            Dict with Authorization and Content-Type headers
        """
        token = self.get_access_token()
        return {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/fhir+json',
            'Accept': 'application/fhir+json'
        }


def get_payer_auth_client(payer_id: str) -> Optional[SMARTAuthClient]:
    """
    Factory function to create auth client for specific payer
    
    Returns None if no auth required (e.g., public test servers)
    
    Credentials loaded from environment variables:
    - PAYER_{ID}_AUTH_URL
    - PAYER_{ID}_CLIENT_ID
    - PAYER_{ID}_CLIENT_SECRET
    
    Args:
        payer_id: Payer identifier (e.g., 'BCBS_CA', 'MEDICAID_CA')
        
    Returns:
        Configured SMARTAuthClient instance or None if no auth needed
        
    Raises:
        ValueError: If credentials not found in environment
    """
    env_prefix = f"PAYER_{payer_id.upper()}"
    
    auth_url = os.getenv(f"{env_prefix}_AUTH_URL")
    
    # Skip auth if URL is "none" or not provided
    if not auth_url or auth_url.lower() == 'none':
        return None
    
    client_id = os.getenv(f"{env_prefix}_CLIENT_ID")
    client_secret = os.getenv(f"{env_prefix}_CLIENT_SECRET")
    
    if not all([client_id, client_secret]):
        raise ValueError(
            f"Missing payer credentials in environment. Required: "
            f"{env_prefix}_AUTH_URL, {env_prefix}_CLIENT_ID, {env_prefix}_CLIENT_SECRET"
        )
    
    return SMARTAuthClient(auth_url, client_id, client_secret)

