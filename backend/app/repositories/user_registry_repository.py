"""
User Registry Repository

Handles data access for the central user registry.
This repository operates on the metadata database, not clinic databases.
"""
from typing import Optional, List
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.user_registry import UserRegistry


class UserRegistryRepository:
    """Repository for user registry operations"""
    
    def __init__(self, db: Session):
        """
        Initialize repository with metadata database session.
        
        Args:
            db: SQLAlchemy session for metadata database
        """
        self.db = db
    
    def get_by_username(self, username: str) -> Optional[UserRegistry]:
        """Get user registry entry by username"""
        return self.db.query(UserRegistry).filter(
            UserRegistry.username == username
        ).first()
    
    def get_by_email(self, email: str) -> Optional[UserRegistry]:
        """Get user registry entry by email"""
        return self.db.query(UserRegistry).filter(
            UserRegistry.email == email
        ).first()
    
    def get_by_username_or_email(self, identifier: str) -> Optional[UserRegistry]:
        """Get user registry entry by username or email"""
        return self.db.query(UserRegistry).filter(
            or_(
                UserRegistry.username == identifier,
                UserRegistry.email == identifier
            )
        ).first()
    
    def get_by_firebase_uid(self, firebase_uid: str) -> Optional[UserRegistry]:
        """Get user registry entry by Firebase UID (Phase 2)"""
        return self.db.query(UserRegistry).filter(
            UserRegistry.firebase_uid == firebase_uid
        ).first()
    
    def get_by_clinic(self, clinic_id: str) -> List[UserRegistry]:
        """Get all user registry entries for a clinic"""
        return self.db.query(UserRegistry).filter(
            UserRegistry.clinic_id == clinic_id
        ).all()
    
    def create(self, username: str, email: str, clinic_id: str, firebase_uid: Optional[str] = None) -> UserRegistry:
        """
        Create a new user registry entry.
        
        Args:
            username: Unique username
            email: Unique email
            clinic_id: Clinic database identifier
            firebase_uid: Optional Firebase UID (Phase 2)
            
        Returns:
            Created UserRegistry entry
        """
        registry_entry = UserRegistry(
            username=username,
            email=email,
            clinic_id=clinic_id,
            firebase_uid=firebase_uid,
            is_active=True,
            failed_login_attempts=0
        )
        self.db.add(registry_entry)
        self.db.commit()
        self.db.refresh(registry_entry)
        return registry_entry
    
    def update_firebase_uid(self, username: str, firebase_uid: str) -> Optional[UserRegistry]:
        """Update Firebase UID for a user (Phase 2)"""
        entry = self.get_by_username(username)
        if entry:
            entry.firebase_uid = firebase_uid
            self.db.commit()
            self.db.refresh(entry)
        return entry
    
    def deactivate(self, username: str) -> Optional[UserRegistry]:
        """Deactivate a user registry entry"""
        entry = self.get_by_username(username)
        if entry:
            entry.is_active = False
            self.db.commit()
            self.db.refresh(entry)
        return entry
    
    def reactivate(self, username: str) -> Optional[UserRegistry]:
        """Reactivate a user registry entry"""
        entry = self.get_by_username(username)
        if entry:
            entry.is_active = True
            entry.failed_login_attempts = 0
            entry.locked_until = None
            self.db.commit()
            self.db.refresh(entry)
        return entry
    
    def record_failed_login(self, username: str, max_attempts: int = 5, lockout_minutes: int = 15) -> Optional[UserRegistry]:
        """
        Record a failed login attempt and lock account if threshold exceeded.
        
        Args:
            username: Username that failed login
            max_attempts: Maximum attempts before lockout (default: 5)
            lockout_minutes: Minutes to lock account (default: 15)
            
        Returns:
            Updated UserRegistry entry
        """
        entry = self.get_by_username(username)
        if entry:
            entry.failed_login_attempts += 1
            entry.last_failed_login = datetime.utcnow()
            
            if entry.failed_login_attempts >= max_attempts:
                entry.locked_until = datetime.utcnow() + timedelta(minutes=lockout_minutes)
            
            self.db.commit()
            self.db.refresh(entry)
        return entry
    
    def reset_failed_attempts(self, username: str) -> Optional[UserRegistry]:
        """Reset failed login attempts after successful login"""
        entry = self.get_by_username(username)
        if entry:
            entry.failed_login_attempts = 0
            entry.locked_until = None
            self.db.commit()
            self.db.refresh(entry)
        return entry
    
    def delete(self, username: str) -> bool:
        """
        Delete a user registry entry.
        WARNING: This should only be done when the user is also deleted from their clinic DB.
        
        Args:
            username: Username to delete
            
        Returns:
            True if deleted, False if not found
        """
        entry = self.get_by_username(username)
        if entry:
            self.db.delete(entry)
            self.db.commit()
            return True
        return False
    
    def username_exists(self, username: str) -> bool:
        """Check if username exists in registry"""
        return self.db.query(UserRegistry).filter(
            UserRegistry.username == username
        ).count() > 0
    
    def email_exists(self, email: str) -> bool:
        """Check if email exists in registry"""
        return self.db.query(UserRegistry).filter(
            UserRegistry.email == email
        ).count() > 0

