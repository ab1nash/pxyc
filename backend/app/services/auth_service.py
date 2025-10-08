"""
Authentication Service

Business logic for user authentication, login, and token management.
This service coordinates between the metadata database (user registry)
and clinic databases (actual user data).
"""
from typing import Optional, Dict, Any, Tuple
from datetime import datetime
from sqlalchemy.orm import Session

from app.core.auth_core.jwt_handler import (
    create_access_token,
    create_refresh_token,
    verify_password,
    get_password_hash,
    verify_token
)
from app.repositories.user_registry_repository import UserRegistryRepository
from app.repositories.user_repository import UserRepository
from app.models.user_registry import UserRegistry
from app.models.database_models import User
from app.database import get_db_session
from app.metadata_db import get_metadata_session
from app.core.logging_core import Logger, LogAction, LogSeverity


class AuthService:
    """
    Authentication service handling login, registration, and token management.
    """

    def __init__(self, metadata_db: Session):
        """
        Initialize auth service with metadata database session.
        
        Args:
            metadata_db: SQLAlchemy session for metadata database
        """
        self.metadata_db = metadata_db
        self.registry_repo = UserRegistryRepository(metadata_db)

    def login(
        self, username_or_email: str, password: str, ip_address: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Authenticate user and generate tokens.

        Process:
        1. Look up user in central registry to get clinic_id
        2. Authenticate against clinic database
        3. Generate JWT tokens with clinic_id claim

        Args:
            username_or_email: Username or email address
            password: Plain text password
            ip_address: IP address of the client (optional)

        Returns:
            Dictionary containing:
                - access_token: JWT access token
                - refresh_token: JWT refresh token
                - token_type: "bearer"
                - user: User information dict

        Raises:
            ValueError: If authentication fails
        """
        # Step 1: Look up user in registry
        registry_entry = self.registry_repo.get_by_username_or_email(username_or_email)

        if not registry_entry:
            Logger.auth_event(
                action=LogAction.LOGIN_FAILED,
                username=username_or_email,
                clinic_id="unknown",
                ip_address=ip_address,
                success=False,
                error="Invalid username or password",
            )
            raise ValueError("Invalid username or password")

        # Check if account is locked
        if registry_entry.is_locked():
            Logger.auth_event(
                action=LogAction.LOGIN_FAILED,
                username=registry_entry.username,
                clinic_id=registry_entry.clinic_id,
                ip_address=ip_address,
                success=False,
                error="Account locked due to multiple failed attempts",
            )
            raise ValueError(f"Account is locked until {registry_entry.locked_until.strftime('%Y-%m-%d %H:%M:%S UTC')}. Please try again later or contact support.")

        # Check if account is active
        if not registry_entry.is_active:
            Logger.auth_event(
                action=LogAction.LOGIN_FAILED,
                username=registry_entry.username,
                clinic_id=registry_entry.clinic_id,
                ip_address=ip_address,
                success=False,
                error="Account inactive",
            )
            raise ValueError("Account is inactive. Please contact support.")

        # Step 2: Get clinic database and authenticate
        clinic_id = registry_entry.clinic_id
        clinic_db = get_db_session(clinic_id)

        try:
            user_repo = UserRepository(clinic_db)
            user = user_repo.get_by_username(registry_entry.username, clinic_id)

            if not user:
                # User exists in registry but not in clinic DB - data inconsistency
                self.registry_repo.record_failed_login(registry_entry.username)
                Logger.auth_event(
                    action=LogAction.LOGIN_FAILED,
                    username=registry_entry.username,
                    clinic_id=clinic_id,
                    ip_address=ip_address,
                    success=False,
                    error="User not found in clinic database",
                )
                raise ValueError("Invalid username or password")

            # Verify password
            if not verify_password(password, user.hashed_password):
                self.registry_repo.record_failed_login(registry_entry.username)
                Logger.auth_event(
                    action=LogAction.LOGIN_FAILED,
                    username=registry_entry.username,
                    clinic_id=clinic_id,
                    ip_address=ip_address,
                    success=False,
                    error="Invalid password",
                )
                raise ValueError("Invalid username or password")

            # Check if user is active in clinic DB
            if not user.is_active:
                Logger.auth_event(
                    action=LogAction.LOGIN_FAILED,
                    username=registry_entry.username,
                    clinic_id=clinic_id,
                    ip_address=ip_address,
                    success=False,
                    error="User inactive in clinic database",
                )
                raise ValueError("Account is inactive. Please contact support.")

            # Step 3: Authentication successful - generate tokens
            self.registry_repo.reset_failed_attempts(registry_entry.username)

            # Create token payload
            token_data = {
                "user_id": user.id,
                "username": user.username,
                "email": user.email,
                "clinic_id": clinic_id,
                "role": user.role.value
            }

            access_token = create_access_token(token_data)
            refresh_token = create_refresh_token({
                "user_id": user.id,
                "clinic_id": clinic_id
            })

            # Update last login time in clinic DB
            user_repo.update_last_login(user.id, clinic_id)

            # Log successful login
            Logger.auth_event(
                action=LogAction.LOGIN_SUCCESS,
                username=user.username,
                clinic_id=clinic_id,
                ip_address=ip_address,
                success=True,
            )

            return {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "full_name": user.full_name,
                    "role": user.role.value,
                    "clinic_id": clinic_id,  # Include for frontend awareness (not a security issue)
                    "is_active": user.is_active,
                    "phone": user.phone,
                    "license_number": user.license_number,
                    "specialization": user.specialization,
                }
            }

        finally:
            clinic_db.close()

    def refresh_access_token(self, refresh_token: str) -> Dict[str, str]:
        """
        Generate new access token from refresh token.
        
        Args:
            refresh_token: Valid refresh token
            
        Returns:
            Dictionary with new access_token and token_type
            
        Raises:
            ValueError: If refresh token is invalid
        """
        payload = verify_token(refresh_token)

        if not payload or payload.get("type") != "refresh":
            raise ValueError("Invalid refresh token")

        user_id = payload.get("user_id")
        clinic_id = payload.get("clinic_id")

        if not user_id or not clinic_id:
            raise ValueError("Invalid refresh token payload")

        # Get user from clinic database to ensure still active
        clinic_db = get_db_session(clinic_id)
        try:
            user_repo = UserRepository(clinic_db)
            user = clinic_db.query(User).filter(User.id == user_id).first()

            if not user or not user.is_active:
                raise ValueError("User not found or inactive")

            # Check registry
            registry_entry = self.registry_repo.get_by_username(user.username)
            if not registry_entry or not registry_entry.is_active:
                raise ValueError("User not found or inactive")

            # Create new access token
            token_data = {
                "user_id": user.id,
                "username": user.username,
                "email": user.email,
                "clinic_id": clinic_id,
                "role": user.role.value
            }

            access_token = create_access_token(token_data)

            return {
                "access_token": access_token,
                "token_type": "bearer"
            }

        finally:
            clinic_db.close()

    def register_user_in_registry(self, username: str, email: str, clinic_id: str) -> UserRegistry:
        """
        Register a new user in the central registry.
        This should be called when creating a new user in a clinic database.
        
        Args:
            username: Unique username
            email: Unique email
            clinic_id: Clinic database identifier
            
        Returns:
            Created UserRegistry entry
            
        Raises:
            ValueError: If username or email already exists
        """
        # Check if username exists
        if self.registry_repo.username_exists(username):
            raise ValueError(f"Username '{username}' already exists")

        # Check if email exists
        if self.registry_repo.email_exists(email):
            raise ValueError(f"Email '{email}' already exists")

        # Create registry entry
        return self.registry_repo.create(username, email, clinic_id)

    def remove_user_from_registry(self, username: str) -> bool:
        """
        Remove user from central registry.
        This should be called when deleting a user from a clinic database.
        
        Args:
            username: Username to remove
            
        Returns:
            True if removed, False if not found
        """
        return self.registry_repo.delete(username)

    def validate_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Validate a JWT token and return payload.
        
        Args:
            token: JWT token string
            
        Returns:
            Token payload if valid, None if invalid
        """
        return verify_token(token)


def get_auth_service() -> AuthService:
    """
    Factory function to get AuthService instance.
    Creates a new metadata database session.
    
    Returns:
        AuthService instance
    """
    metadata_db = get_metadata_session()
    return AuthService(metadata_db)
