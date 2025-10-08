"""
Logging Decorators and Helpers
Provides convenient decorators for logging common operations
"""
from functools import wraps
from typing import Callable, Optional
from fastapi import Request
from .logger import Logger
from .enums import LogAction


def log_data_operation(action: LogAction, resource_type: str):
    """
    Decorator to log data access operations
    
    Usage:
        @log_data_operation(LogAction.PATIENT_VIEWED, "patient")
        async def get_patient(patient_id: str, auth_context: AuthContext):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract auth context and request from kwargs
            auth_context = kwargs.get('auth_context')
            request = kwargs.get('request')
            
            # Get resource_id from kwargs (common patterns)
            resource_id = (
                kwargs.get('patient_id') or 
                kwargs.get('session_id') or 
                kwargs.get('claim_id') or 
                kwargs.get('user_id') or
                kwargs.get('id') or
                'unknown'
            )
            
            # Extract IP address if request is available
            ip_address = None
            if request and hasattr(request, 'client'):
                ip_address = request.client.host if request.client else None
            
            # Log the operation
            if auth_context:
                Logger.data_access(
                    action=action,
                    user_id=auth_context.user_id,
                    username=auth_context.username,
                    clinic_id=auth_context.clinic_id,
                    resource_type=resource_type,
                    resource_id=str(resource_id),
                    ip_address=ip_address
                )
            
            # Execute the actual function
            return await func(*args, **kwargs)
        
        return wrapper
    return decorator


def extract_client_ip(request: Request) -> Optional[str]:
    """
    Extract client IP address from request
    Handles proxy headers (X-Forwarded-For, X-Real-IP)
    """
    # Check proxy headers first
    forwarded_for = request.headers.get('X-Forwarded-For')
    if forwarded_for:
        # X-Forwarded-For can contain multiple IPs, get the first one
        return forwarded_for.split(',')[0].strip()
    
    real_ip = request.headers.get('X-Real-IP')
    if real_ip:
        return real_ip.strip()
    
    # Fallback to direct client IP
    if request.client:
        return request.client.host
    
    return None

