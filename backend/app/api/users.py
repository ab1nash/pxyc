"""
User API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.services.user_service import UserService
from app.models.database_models import UserRole
from app.core.auth_core.auth_middleware import (
    get_current_auth_context,
    get_db_for_auth_context,
    AuthContext,
)
from app.api.mappers import user_to_dict

router = APIRouter()

# Request/Response models
class UserCreateRequest(BaseModel):
    username: str
    email: str
    full_name: str
    role: str
    password: str
    phone: Optional[str] = None
    license_number: Optional[str] = None
    specialization: Optional[str] = None

class UserUpdateRequest(BaseModel):
    email: Optional[str] = None
    full_name: Optional[str] = None
    phone: Optional[str] = None
    license_number: Optional[str] = None
    specialization: Optional[str] = None

class UserChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str

class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    full_name: str
    role: str
    is_active: bool
    phone: Optional[str]
    license_number: Optional[str]
    specialization: Optional[str]
    created_at: str
    updated_at: str

class UserLoginRequest(BaseModel):
    username: str
    password: str

class UserLoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


@router.post("/", response_model=UserResponse)
async def create_user(
    user_data: UserCreateRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Create a new user"""
    try:
        clinic_id = auth_context.clinic_id
        user_service = UserService(db)

        # Convert to dict
        user_dict = user_data.dict()
        user_dict['hashed_password'] = user_dict.pop('password')  # Rename password to hashed_password

        # Validate data
        errors = user_service.validate_user_data(user_dict)
        if errors:
            raise HTTPException(status_code=400, detail=f"Validation errors: {', '.join(errors)}")

        user = user_service.create_user(clinic_id, user_dict)

        return UserResponse(**user_to_dict(user))

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating user: {str(e)}")


@router.post("/login", response_model=UserLoginResponse)
async def login_user(
    login_data: UserLoginRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Authenticate user and return access token (DEPRECATED - use /api/v1/auth/login)"""
    try:
        clinic_id = auth_context.clinic_id
        user_service = UserService(db)

        user = user_service.authenticate_user(login_data.username, login_data.password, clinic_id)

        if not user:
            raise HTTPException(status_code=401, detail="Invalid username or password")

        # In a real implementation, you would generate a JWT token here
        # For now, we'll return a simple response
        access_token = "mock_jwt_token_here"

        return UserLoginResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(**user_to_dict(user)),
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error authenticating user: {str(e)}")


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get user by ID"""
    clinic_id = auth_context.clinic_id
    user_service = UserService(db)
    user = user_service.get_user(user_id, clinic_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return UserResponse(**user_to_dict(user))


@router.get("/", response_model=List[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    role: Optional[str] = None,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """List users with optional role filtering"""
    clinic_id = auth_context.clinic_id
    user_service = UserService(db)

    # Convert role string to enum if provided
    role_enum = None
    if role:
        try:
            role_enum = UserRole(role)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid role: {role}")

    users = user_service.get_users(clinic_id, skip, limit, role_enum)

    return [UserResponse(**user_to_dict(user)) for user in users]


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    user_data: UserUpdateRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Update user information"""
    try:
        clinic_id = auth_context.clinic_id
        user_service = UserService(db)

        # Convert to dict and filter out None values
        update_dict = {k: v for k, v in user_data.dict().items() if v is not None}

        user = user_service.update_user(user_id, clinic_id, update_dict)

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        return UserResponse(**user_to_dict(user))

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating user: {str(e)}")


@router.post("/{user_id}/change-password")
async def change_password(
    user_id: str,
    password_data: UserChangePasswordRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Change user password"""
    try:
        clinic_id = auth_context.clinic_id
        user_service = UserService(db)

        success = user_service.change_password(
            user_id, 
            clinic_id, 
            password_data.old_password, 
            password_data.new_password
        )

        if not success:
            raise HTTPException(status_code=400, detail="Invalid old password")

        return {"message": "Password changed successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error changing password: {str(e)}")


@router.post("/{user_id}/deactivate")
async def deactivate_user(
    user_id: str,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Deactivate a user"""
    try:
        clinic_id = auth_context.clinic_id
        user_service = UserService(db)
        user = user_service.deactivate_user(user_id, clinic_id)

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        return {"message": "User deactivated successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deactivating user: {str(e)}")


@router.get("/role/doctors")
async def get_doctors(
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get all doctors in clinic"""
    clinic_id = auth_context.clinic_id
    user_service = UserService(db)
    doctors = user_service.get_doctors(clinic_id)

    return [UserResponse(**user_to_dict(user)) for user in doctors]


@router.get("/role/admins")
async def get_admins(
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get all admins in clinic"""
    clinic_id = auth_context.clinic_id
    user_service = UserService(db)
    admins = user_service.get_admins(clinic_id)

    return [UserResponse(**user_to_dict(user)) for user in admins]


@router.get("/role/billers")
async def get_billers(
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get all billers in clinic"""
    clinic_id = auth_context.clinic_id
    user_service = UserService(db)
    billers = user_service.get_billers(clinic_id)

    return [UserResponse(**user_to_dict(user)) for user in billers]


@router.get("/statistics/dashboard")
async def get_user_statistics(
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get user statistics for dashboard"""
    clinic_id = auth_context.clinic_id
    user_service = UserService(db)
    return user_service.get_user_statistics(clinic_id)
