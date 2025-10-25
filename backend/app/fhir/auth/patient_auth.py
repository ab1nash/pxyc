"""
Patient Authentication - SMART on FHIR Patient Scope
Validates patient-scoped access tokens for Patient Access API
"""
from datetime import datetime
from typing import Dict, Optional


class PatientAuthError(Exception):
    """Exception raised for patient authentication failures"""
    pass


def validate_patient_token(token_data: Dict) -> str:
    """
    Validate patient-scoped access token
    
    Per CMS Patient Access API requirement:
    - Token must have patient scope
    - Token must not be expired
    - Token must contain patient identifier
    
    Args:
        token_data: Decoded JWT token data
        
    Returns:
        Patient ID from token
        
    Raises:
        PatientAuthError: If token is invalid or expired
    """
    if not token_data:
        raise PatientAuthError("Authentication required")
    
    # Check expiration
    exp = token_data.get('exp')
    if exp:
        if datetime.now().timestamp() > exp:
            raise PatientAuthError("Token expired")
    
    # Check scope
    scope = token_data.get('scope', '')
    if 'patient/' not in scope.lower():
        raise PatientAuthError("Patient scope required")
    
    # Extract patient ID
    patient_id = token_data.get('patient')
    if not patient_id:
        raise PatientAuthError("Patient identifier not found in token")
    
    return patient_id


def verify_patient_token(token: Optional[str]) -> str:
    """
    Verify patient access token and extract patient ID
    
    This is a simplified version for testing.
    In production, use proper JWT validation with public keys.
    
    Args:
        token: Bearer token string
        
    Returns:
        Patient ID
        
    Raises:
        PatientAuthError: If token is invalid
    """
    if not token:
        raise PatientAuthError("Authentication required")
    
    # For testing: accept tokens in format "patient-{id}"
    # Production: decode JWT and validate signature
    if token.startswith('patient-'):
        return token
    
    raise PatientAuthError("Invalid token")


def get_patient_scope_permissions(scope: str) -> Dict[str, bool]:
    """
    Parse patient scope and return permissions
    
    Args:
        scope: Space-separated scope string (e.g., "patient/ClaimResponse.read patient/Observation.read")
        
    Returns:
        Dict of resource type to read permission
    """
    permissions = {}
    
    for scope_item in scope.split():
        if scope_item.startswith('patient/'):
            parts = scope_item.split('/')
            if len(parts) == 2:
                resource_permission = parts[1]
                if '.' in resource_permission:
                    resource_type, permission = resource_permission.split('.')
                    if permission == 'read':
                        permissions[resource_type] = True
    
    return permissions

