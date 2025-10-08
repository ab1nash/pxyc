"""
User service with business logic
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from app.repositories.user_repository import UserRepository
from app.models.database_models import User, UserRole
from app.metadata_db import get_metadata_session
from app.repositories.user_registry_repository import UserRegistryRepository
from app.core.logging_core import Logger, LogAction

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserService:
    """User service with business logic"""

    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)

    def create_user(self, clinic_id: str, user_data: Dict[str, Any]) -> User:
        """
        Create a new user with validation.
        Also registers user in central registry for authentication routing.
        """
        # Validate required fields
        required_fields = [
            'username', 'email', 'full_name', 'role', 'hashed_password'
        ]

        for field in required_fields:
            if field not in user_data or not user_data[field]:
                raise ValueError(f"Missing required field: {field}")

        # Validate role
        try:
            user_data['role'] = UserRole(user_data['role'])
        except ValueError:
            raise ValueError(f"Invalid role: {user_data['role']}")

        # Hash password if not already hashed
        if not user_data['hashed_password'].startswith('$2b$'):
            user_data['hashed_password'] = self.hash_password(user_data['hashed_password'])

        # Add clinic_id
        user_data['clinic_id'] = clinic_id

        # Register in central registry first
        metadata_db = get_metadata_session()
        try:
            registry_repo = UserRegistryRepository(metadata_db)

            # Check if username or email already exists
            if registry_repo.username_exists(user_data["username"]):
                raise ValueError(f"Username '{user_data['username']}' already exists")
            if registry_repo.email_exists(user_data["email"]):
                raise ValueError(f"Email '{user_data['email']}' already exists")

            # Create registry entry
            registry_repo.create(
                username=user_data["username"],
                email=user_data["email"],
                clinic_id=clinic_id,
            )
        finally:
            metadata_db.close()

        # Create user in clinic database
        try:
            new_user = self.user_repo.create(user_data)

            # Log user creation
            Logger.log(
                action=LogAction.USER_CREATED,
                clinic_id=clinic_id,
                resource_type="user",
                resource_id=new_user.id,
                details={"username": new_user.username, "role": new_user.role.value},
            )

            return new_user
        except Exception as e:
            # Rollback registry entry if clinic user creation fails
            metadata_db = get_metadata_session()
            try:
                registry_repo = UserRegistryRepository(metadata_db)
                registry_repo.delete(user_data["username"])
            finally:
                metadata_db.close()
            raise e

    def get_user(self, user_id: str, clinic_id: str) -> Optional[User]:
        """Get user by ID"""
        return self.user_repo.get(user_id, clinic_id)

    def get_users(
        self, 
        clinic_id: str, 
        skip: int = 0, 
        limit: int = 100,
        role: Optional[UserRole] = None
    ) -> List[User]:
        """Get users with optional role filtering"""
        if role:
            return self.user_repo.get_users_by_role(clinic_id, role, skip, limit)
        return self.user_repo.get_multi(clinic_id, skip, limit)

    def get_user_by_username(self, username: str, clinic_id: str) -> Optional[User]:
        """Get user by username"""
        return self.user_repo.get_by_username(username, clinic_id)

    def get_user_by_email(self, email: str, clinic_id: str) -> Optional[User]:
        """Get user by email"""
        return self.user_repo.get_by_email(email, clinic_id)

    def update_user(
        self,
        user_id: str,
        clinic_id: str,
        update_data: Dict[str, Any],
        admin_user_id: Optional[str] = None,
    ) -> Optional[User]:
        """Update user information"""
        # Hash password if provided
        if 'hashed_password' in update_data and not update_data['hashed_password'].startswith('$2b$'):
            update_data['hashed_password'] = self.hash_password(update_data['hashed_password'])

        updated_user = self.user_repo.update(user_id, clinic_id, update_data)

        if updated_user:
            # Log user update
            Logger.log(
                action=LogAction.USER_UPDATED,
                user_id=admin_user_id,
                clinic_id=clinic_id,
                resource_type="user",
                resource_id=user_id,
                details={
                    "updated_fields": list(update_data.keys()),
                    "target_username": updated_user.username,
                },
            )

        return updated_user

    def delete_user(
        self, user_id: str, clinic_id: str, admin_user_id: Optional[str] = None
    ) -> bool:
        """
        Delete user from clinic database and central registry.
        """
        # Get user first to get username
        user = self.user_repo.get(user_id, clinic_id)
        if not user:
            return False

        username = user.username
        user_role = user.role.value

        # Delete from clinic database
        deleted = self.user_repo.delete(user_id, clinic_id)

        # Delete from central registry if clinic deletion succeeded
        if deleted:
            metadata_db = get_metadata_session()
            try:
                registry_repo = UserRegistryRepository(metadata_db)
                registry_repo.delete(username)
            finally:
                metadata_db.close()

            # Log user deletion
            Logger.log(
                action=LogAction.USER_DELETED,
                user_id=admin_user_id,
                clinic_id=clinic_id,
                resource_type="user",
                resource_id=user_id,
                details={"deleted_username": username, "deleted_user_role": user_role},
            )

        return deleted

    def authenticate_user(
        self, 
        username: str, 
        password: str, 
        clinic_id: str
    ) -> Optional[User]:
        """Authenticate user with username and password"""
        user = self.user_repo.get_by_username(username, clinic_id)
        if not user:
            return None

        if not self.verify_password(password, user.hashed_password):
            return None

        return user

    def change_password(
        self, 
        user_id: str, 
        clinic_id: str, 
        old_password: str, 
        new_password: str
    ) -> bool:
        """Change user password"""
        user = self.user_repo.get(user_id, clinic_id)
        if not user:
            return False

        if not self.verify_password(old_password, user.hashed_password):
            return False

        hashed_new_password = self.hash_password(new_password)
        self.user_repo.update(user_id, clinic_id, {'hashed_password': hashed_new_password})
        return True

    def deactivate_user(
        self, user_id: str, clinic_id: str, admin_user_id: Optional[str] = None
    ) -> Optional[User]:
        """Deactivate a user"""
        deactivated_user = self.user_repo.deactivate_user(user_id, clinic_id)

        if deactivated_user:
            # Log user deactivation
            Logger.log(
                action=LogAction.USER_DEACTIVATED,
                user_id=admin_user_id,
                clinic_id=clinic_id,
                resource_type="user",
                resource_id=user_id,
                details={"deactivated_username": deactivated_user.username},
            )

        return deactivated_user

    def get_doctors(self, clinic_id: str) -> List[User]:
        """Get all doctors in clinic"""
        return self.user_repo.get_doctors(clinic_id)

    def get_admins(self, clinic_id: str) -> List[User]:
        """Get all admins in clinic"""
        return self.user_repo.get_admins(clinic_id)

    def get_billers(self, clinic_id: str) -> List[User]:
        """Get all billers in clinic"""
        return self.user_repo.get_billers(clinic_id)

    def get_user_statistics(self, clinic_id: str) -> Dict[str, Any]:
        """Get user statistics for dashboard"""
        return self.user_repo.get_user_statistics(clinic_id)

    def hash_password(self, password: str) -> str:
        """Hash a password"""
        return pwd_context.hash(password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        return pwd_context.verify(plain_password, hashed_password)

    def validate_user_data(self, user_data: Dict[str, Any]) -> List[str]:
        """Validate user data and return list of errors"""
        errors = []

        # Validate required fields
        required_fields = ['username', 'email', 'full_name', 'role']
        for field in required_fields:
            if not user_data.get(field):
                errors.append(f"{field.replace('_', ' ').title()} is required")

        # Validate email format
        if user_data.get('email') and '@' not in user_data['email']:
            errors.append("Email must be a valid email address")

        # Validate role
        if user_data.get('role'):
            valid_roles = [e.value for e in UserRole]
            if user_data['role'] not in valid_roles:
                errors.append(f"Role must be one of: {', '.join(valid_roles)}")

        # Validate username length
        if user_data.get('username') and len(user_data['username']) < 3:
            errors.append("Username must be at least 3 characters long")

        # Validate password strength
        if user_data.get('hashed_password') and len(user_data['hashed_password']) < 8:
            errors.append("Password must be at least 8 characters long")

        return errors
