"""
User API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.user_service import UserService
from app.models.database_models import UserRole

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
async def create_user(user_data: UserCreateRequest, clinic_id: str = "default_clinic", db: Session = Depends(get_db)):
    """Create a new user"""
    try:
        user_service = UserService(db)
        
        # Convert to dict
        user_dict = user_data.dict()
        user_dict['hashed_password'] = user_dict.pop('password')  # Rename password to hashed_password
        
        # Validate data
        errors = user_service.validate_user_data(user_dict)
        if errors:
            raise HTTPException(status_code=400, detail=f"Validation errors: {', '.join(errors)}")
        
        user = user_service.create_user(clinic_id, user_dict)
        
        return UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            role=user.role.value,
            is_active=user.is_active,
            phone=user.phone,
            license_number=user.license_number,
            specialization=user.specialization,
            created_at=user.created_at.isoformat(),
            updated_at=user.updated_at.isoformat()
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating user: {str(e)}")

@router.post("/login", response_model=UserLoginResponse)
async def login_user(login_data: UserLoginRequest, clinic_id: str = "default_clinic", db: Session = Depends(get_db)):
    """Authenticate user and return access token"""
    try:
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
            user=UserResponse(
                id=user.id,
                username=user.username,
                email=user.email,
                full_name=user.full_name,
                role=user.role.value,
                is_active=user.is_active,
                phone=user.phone,
                license_number=user.license_number,
                specialization=user.specialization,
                created_at=user.created_at.isoformat(),
                updated_at=user.updated_at.isoformat()
            )
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error authenticating user: {str(e)}")

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: str, clinic_id: str = "default_clinic", db: Session = Depends(get_db)):
    """Get user by ID"""
    user_service = UserService(db)
    user = user_service.get_user(user_id, clinic_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        role=user.role.value,
        is_active=user.is_active,
        phone=user.phone,
        license_number=user.license_number,
        specialization=user.specialization,
        created_at=user.created_at.isoformat(),
        updated_at=user.updated_at.isoformat()
    )

@router.get("/", response_model=List[UserResponse])
async def list_users(
    clinic_id: str = "default_clinic",
    skip: int = 0,
    limit: int = 100,
    role: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List users with optional role filtering"""
    user_service = UserService(db)
    
    # Convert role string to enum if provided
    role_enum = None
    if role:
        try:
            role_enum = UserRole(role)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid role: {role}")
    
    users = user_service.get_users(clinic_id, skip, limit, role_enum)
    
    return [
        UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            role=user.role.value,
            is_active=user.is_active,
            phone=user.phone,
            license_number=user.license_number,
            specialization=user.specialization,
            created_at=user.created_at.isoformat(),
            updated_at=user.updated_at.isoformat()
        )
        for user in users
    ]

@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    user_data: UserUpdateRequest,
    clinic_id: str = "default_clinic",
    db: Session = Depends(get_db)
):
    """Update user information"""
    try:
        user_service = UserService(db)
        
        # Convert to dict and filter out None values
        update_dict = {k: v for k, v in user_data.dict().items() if v is not None}
        
        user = user_service.update_user(user_id, clinic_id, update_dict)
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            role=user.role.value,
            is_active=user.is_active,
            phone=user.phone,
            license_number=user.license_number,
            specialization=user.specialization,
            created_at=user.created_at.isoformat(),
            updated_at=user.updated_at.isoformat()
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating user: {str(e)}")

@router.post("/{user_id}/change-password")
async def change_password(
    user_id: str,
    password_data: UserChangePasswordRequest,
    clinic_id: str = "default_clinic",
    db: Session = Depends(get_db)
):
    """Change user password"""
    try:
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
async def deactivate_user(user_id: str, clinic_id: str = "default_clinic", db: Session = Depends(get_db)):
    """Deactivate a user"""
    try:
        user_service = UserService(db)
        user = user_service.deactivate_user(user_id, clinic_id)
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {"message": "User deactivated successfully"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deactivating user: {str(e)}")

@router.get("/role/doctors")
async def get_doctors(clinic_id: str = "default_clinic", db: Session = Depends(get_db)):
    """Get all doctors in clinic"""
    user_service = UserService(db)
    doctors = user_service.get_doctors(clinic_id)
    
    return [
        UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            role=user.role.value,
            is_active=user.is_active,
            phone=user.phone,
            license_number=user.license_number,
            specialization=user.specialization,
            created_at=user.created_at.isoformat(),
            updated_at=user.updated_at.isoformat()
        )
        for user in doctors
    ]

@router.get("/role/admins")
async def get_admins(clinic_id: str = "default_clinic", db: Session = Depends(get_db)):
    """Get all admins in clinic"""
    user_service = UserService(db)
    admins = user_service.get_admins(clinic_id)
    
    return [
        UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            role=user.role.value,
            is_active=user.is_active,
            phone=user.phone,
            license_number=user.license_number,
            specialization=user.specialization,
            created_at=user.created_at.isoformat(),
            updated_at=user.updated_at.isoformat()
        )
        for user in admins
    ]

@router.get("/role/billers")
async def get_billers(clinic_id: str = "default_clinic", db: Session = Depends(get_db)):
    """Get all billers in clinic"""
    user_service = UserService(db)
    billers = user_service.get_billers(clinic_id)
    
    return [
        UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            role=user.role.value,
            is_active=user.is_active,
            phone=user.phone,
            license_number=user.license_number,
            specialization=user.specialization,
            created_at=user.created_at.isoformat(),
            updated_at=user.updated_at.isoformat()
        )
        for user in billers
    ]

@router.get("/statistics/dashboard")
async def get_user_statistics(clinic_id: str = "default_clinic", db: Session = Depends(get_db)):
    """Get user statistics for dashboard"""
    user_service = UserService(db)
    return user_service.get_user_statistics(clinic_id)
