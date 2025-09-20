"""
User repository with specialized operations
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_

from .base_repository import BaseRepository
from app.models.database_models import User, UserRole


class UserRepository(BaseRepository[User]):
    """User repository with specialized operations"""
    
    def __init__(self, db: Session):
        super().__init__(db, User)
    
    def get_by_username(self, username: str, clinic_id: str) -> Optional[User]:
        """Get user by username"""
        return self.db.query(User).filter(
            and_(
                User.username == username,
                User.clinic_id == clinic_id,
                User.is_active == True
            )
        ).first()
    
    def get_by_email(self, email: str, clinic_id: str) -> Optional[User]:
        """Get user by email"""
        return self.db.query(User).filter(
            and_(
                User.email == email,
                User.clinic_id == clinic_id,
                User.is_active == True
            )
        ).first()
    
    def get_users_by_role(
        self, 
        clinic_id: str, 
        role: UserRole,
        skip: int = 0,
        limit: int = 100
    ) -> List[User]:
        """Get users by role"""
        return self.db.query(User).filter(
            and_(
                User.clinic_id == clinic_id,
                User.role == role,
                User.is_active == True
            )
        ).offset(skip).limit(limit).all()
    
    def get_doctors(self, clinic_id: str) -> List[User]:
        """Get all doctors in clinic"""
        return self.get_users_by_role(clinic_id, UserRole.DOCTOR)
    
    def get_admins(self, clinic_id: str) -> List[User]:
        """Get all admins in clinic"""
        return self.get_users_by_role(clinic_id, UserRole.ADMIN)
    
    def get_billers(self, clinic_id: str) -> List[User]:
        """Get all billers in clinic"""
        return self.get_users_by_role(clinic_id, UserRole.BILLER)
    
    def authenticate_user(
        self, 
        username: str, 
        password: str, 
        clinic_id: str
    ) -> Optional[User]:
        """Authenticate user (password hashing should be done in service layer)"""
        user = self.get_by_username(username, clinic_id)
        if not user:
            return None
        
        # Password verification should be done in service layer
        # This is just a placeholder
        return user
    
    def update_last_login(self, user_id: str, clinic_id: str) -> Optional[User]:
        """Update user's last login time"""
        user = self.get(user_id, clinic_id)
        if not user:
            return None
        
        # Add last_login field to User model if needed
        # user.last_login = datetime.utcnow()
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def deactivate_user(self, user_id: str, clinic_id: str) -> Optional[User]:
        """Deactivate a user"""
        user = self.get(user_id, clinic_id)
        if not user:
            return None
        
        user.is_active = False
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def get_user_statistics(self, clinic_id: str) -> Dict[str, Any]:
        """Get user statistics for dashboard"""
        total_users = self.count(clinic_id)
        
        active_users = self.db.query(User).filter(
            and_(
                User.clinic_id == clinic_id,
                User.is_active == True
            )
        ).count()
        
        doctors = self.db.query(User).filter(
            and_(
                User.clinic_id == clinic_id,
                User.role == UserRole.DOCTOR,
                User.is_active == True
            )
        ).count()
        
        admins = self.db.query(User).filter(
            and_(
                User.clinic_id == clinic_id,
                User.role == UserRole.ADMIN,
                User.is_active == True
            )
        ).count()
        
        billers = self.db.query(User).filter(
            and_(
                User.clinic_id == clinic_id,
                User.role == UserRole.BILLER,
                User.is_active == True
            )
        ).count()
        
        return {
            "total_users": total_users,
            "active_users": active_users,
            "doctors": doctors,
            "admins": admins,
            "billers": billers
        }
