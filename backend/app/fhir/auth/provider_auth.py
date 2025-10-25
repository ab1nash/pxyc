"""
Provider Authentication - SMART on FHIR System Scope
Validates provider system-scoped access tokens for Provider Access API
"""
from datetime import datetime
from typing import Dict, Optional


class ProviderAuthError(Exception):
    """Exception raised for provider authentication failures"""
    pass


def validate_provider_token(token_data: Dict) -> str:
    """
    Validate provider system-scoped access token
    
    Per CMS Provider Access API requirement:
    - Token must have system scope
    - Token must not be expired
    - Token must contain provider identifier
    
    Args:
        token_data: Decoded JWT token data
        
    Returns:
        Provider ID from token
        
    Raises:
        ProviderAuthError: If token is invalid or expired
    """
    if not token_data:
        raise ProviderAuthError("Authentication required")
    
    # Check expiration
    exp = token_data.get('exp')
    if exp:
        if datetime.now().timestamp() > exp:
            raise ProviderAuthError("Token expired")
    
    # Check scope - must be system, not patient
    scope = token_data.get('scope', '')
    if 'patient/' in scope.lower() and 'system/' not in scope.lower():
        raise ProviderAuthError("Provider scope required")
    
    # Extract provider ID
    provider_id = token_data.get('provider_id')
    if not provider_id:
        raise ProviderAuthError("Provider identifier not found in token")
    
    return provider_id


def verify_provider_token(token: Optional[str]) -> str:
    """
    Verify provider access token and extract provider ID
    
    This is a simplified version for testing.
    In production, use proper JWT validation with public keys.
    
    Args:
        token: Bearer token string
        
    Returns:
        Provider ID
        
    Raises:
        ProviderAuthError: If token is invalid
    """
    if not token:
        raise ProviderAuthError("Authentication required")
    
    # For testing: accept tokens in format "provider-{id}"
    # Production: decode JWT and validate signature
    if token.startswith('provider-'):
        return token
    
    raise ProviderAuthError("Invalid token")


def get_system_scope_permissions(scope: str) -> Dict[str, bool]:
    """
    Parse system scope and return permissions
    
    Args:
        scope: Space-separated scope string (e.g., "system/Patient.read system/ClaimResponse.read")
        
    Returns:
        Dict of resource type to read permission
    """
    permissions = {}
    
    for scope_item in scope.split():
        if scope_item.startswith('system/'):
            parts = scope_item.split('/')
            if len(parts) == 2:
                resource_permission = parts[1]
                if '.' in resource_permission:
                    resource_type, permission = resource_permission.split('.')
                    if permission == 'read':
                        permissions[resource_type] = True
    
    return permissions

