"""
Central User Registry Model

This module contains the central user registry that maps users to their clinics.
This registry is stored in a separate metadata database and is consulted during login
to determine which clinic database to authenticate against.

Security Note: This is the ONLY cross-clinic data structure in the system.
It contains minimal information (username, email, clinic_id) and is used solely
for routing authentication requests to the correct clinic database.
"""
from sqlalchemy import Column, String, DateTime, Integer, Boolean
from sqlalchemy.sql import func
from datetime import datetime
import uuid

from app.database import Base


class UserRegistry(Base):
    """
    Central registry mapping users to their clinic databases.
    
    This table exists in a separate metadata database (not in clinic databases).
    It's consulted during login to determine which clinic DB to query.
    
    Fields:
        id: Unique identifier
        username: User's username (must be unique across ALL clinics)
        email: User's email (must be unique across ALL clinics)
        clinic_id: Which clinic database this user belongs to
        is_active: Whether this user mapping is active
        firebase_uid: Firebase UID (for Phase 2 Firebase integration)
        failed_login_attempts: Counter for security monitoring
        last_failed_login: Timestamp of last failed login attempt
        locked_until: Account lock timestamp (after multiple failed attempts)
        created_at: When this registry entry was created
        updated_at: When this registry entry was last updated
    """
    __tablename__ = "user_registry"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    clinic_id = Column(String, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Firebase integration (Phase 2)
    firebase_uid = Column(String, unique=True, nullable=True, index=True)
    
    # Security fields
    failed_login_attempts = Column(Integer, default=0)
    last_failed_login = Column(DateTime, nullable=True)
    locked_until = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<UserRegistry(username='{self.username}', email='{self.email}', clinic_id='{self.clinic_id}')>"
    
    def is_locked(self) -> bool:
        """Check if account is currently locked due to failed login attempts"""
        if self.locked_until is None:
            return False
        return datetime.utcnow() < self.locked_until
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "clinic_id": self.clinic_id,
            "is_active": self.is_active,
            "firebase_uid": self.firebase_uid,
            "failed_login_attempts": self.failed_login_attempts,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

