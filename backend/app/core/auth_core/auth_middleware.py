"""
Authentication Middleware

This module provides FastAPI dependencies for authentication and authorization.
It extracts JWT tokens from requests and provides user context to endpoints.
"""
from typing import Optional
from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.auth_core.jwt_handler import verify_token, extract_clinic_id_from_token
from app.database import get_db_session
from app.models.database_models import User
from app.metadata_db import get_metadata_session
from app.models.user_registry import UserRegistry
from app.core.logging_core import Logger, LogAction

# Security scheme for Swagger UI
security = HTTPBearer()


class AuthContext:
    """
    Authentication context containing user and clinic information.
    This is passed to API endpoints via dependency injection.
    """
    def __init__(
        self,
        user_id: str,
        username: str,
        email: str,
        clinic_id: str,
        role: str,
        token: str
    ):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.clinic_id = clinic_id
        self.role = role
        self.token = token
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
            "clinic_id": self.clinic_id,
            "role": self.role
        }
    
    def is_admin(self) -> bool:
        """Check if user is admin"""
        return self.role == "admin"
    
    def is_doctor(self) -> bool:
        """Check if user is doctor"""
        return self.role == "doctor"
    
    def is_biller(self) -> bool:
        """Check if user is biller"""
        return self.role == "biller"


async def get_token_from_header(authorization: str = Header(None)) -> Optional[str]:
    """
    Extract JWT token from Authorization header.
    
    Args:
        authorization: Authorization header value
        
    Returns:
        JWT token string or None
    """
    if not authorization:
        return None
    
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None
    
    return parts[1]


async def get_current_auth_context(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> AuthContext:
    """
    Get the current authenticated user's context.
    This is the main dependency for protected endpoints.
    
    Args:
        credentials: HTTP Bearer credentials from request header
        
    Returns:
        AuthContext with user and clinic information
        
    Raises:
        HTTPException: If token is invalid or user not found
    """
    token = credentials.credentials
    
    # Verify token
    payload = verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Extract claims
    user_id = payload.get("user_id")
    username = payload.get("username")
    email = payload.get("email")
    clinic_id = payload.get("clinic_id")
    role = payload.get("role")
    
    if not all([user_id, username, clinic_id, role]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verify user still exists and is active in registry
    metadata_db = get_metadata_session()
    try:
        registry_entry = metadata_db.query(UserRegistry).filter(
            UserRegistry.username == username,
            UserRegistry.clinic_id == clinic_id
        ).first()
        
        if not registry_entry or not registry_entry.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is inactive",
                headers={"WWW-Authenticate": "Bearer"},
            )
    finally:
        metadata_db.close()
    
    # Create auth context
    return AuthContext(
        user_id=user_id,
        username=username,
        email=email,
        clinic_id=clinic_id,
        role=role,
        token=token
    )


async def get_current_user(
    auth_context: AuthContext = Depends(get_current_auth_context)
) -> User:
    """
    Get the current authenticated user's full User object from their clinic database.
    
    Args:
        auth_context: Authentication context
        
    Returns:
        User object from clinic database
        
    Raises:
        HTTPException: If user not found in clinic database
    """
    # Get session for the user's clinic
    db = get_db_session(auth_context.clinic_id)
    try:
        user = db.query(User).filter(User.id == auth_context.user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found in clinic database"
            )
        return user
    finally:
        db.close()


async def require_admin(
    auth_context: AuthContext = Depends(get_current_auth_context)
) -> AuthContext:
    """
    Dependency that requires admin role.
    
    Args:
        auth_context: Authentication context
        
    Returns:
        AuthContext if user is admin
        
    Raises:
        HTTPException: If user is not admin
    """
    if not auth_context.is_admin():
        Logger.security_event(
            action=LogAction.PRIVILEGE_BREACH_ATTEMPT,
            user_id=auth_context.user_id,
            username=auth_context.username,
            clinic_id=auth_context.clinic_id,
            details={"required_role": "admin", "user_role": auth_context.role},
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return auth_context


async def require_doctor_or_admin(
    auth_context: AuthContext = Depends(get_current_auth_context)
) -> AuthContext:
    """
    Dependency that requires doctor or admin role.
    
    Args:
        auth_context: Authentication context
        
    Returns:
        AuthContext if user is doctor or admin
        
    Raises:
        HTTPException: If user is neither doctor nor admin
    """
    if not (auth_context.is_doctor() or auth_context.is_admin()):
        Logger.security_event(
            action=LogAction.PRIVILEGE_BREACH_ATTEMPT,
            user_id=auth_context.user_id,
            username=auth_context.username,
            clinic_id=auth_context.clinic_id,
            details={
                "required_role": "doctor or admin",
                "user_role": auth_context.role,
            },
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Doctor or admin privileges required"
        )
    return auth_context


def get_db_for_auth_context(auth_context: AuthContext = Depends(get_current_auth_context)):
    """
    Get database session for the authenticated user's clinic.
    This replaces the old get_db dependency that used a hardcoded clinic_id.
    
    Args:
        auth_context: Authentication context containing clinic_id
        
    Yields:
        Database session for user's clinic
    """
    db = get_db_session(auth_context.clinic_id)
    try:
        yield db
    finally:
        db.close()
