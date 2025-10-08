"""
Authentication API Endpoints

These endpoints handle user authentication, login, logout, and token management.
They implement the GCIP-compatible authentication flow with JWT tokens.
"""
from fastapi import APIRouter, HTTPException, Depends, status, Request
from pydantic import BaseModel, EmailStr
from typing import Optional

from app.services.auth_service import get_auth_service, AuthService
from app.core.auth_core.auth_middleware import (
    get_current_auth_context,
    AuthContext
)
from app.core.logging_core import Logger, LogAction, LogSeverity

router = APIRouter()


# Request/Response Models
class LoginRequest(BaseModel):
    """Login request with username/email and password"""
    username: str  # Can be username or email
    password: str
    remember_me: bool = False  # For Phase 2: extended session


class LoginResponse(BaseModel):
    """Login response with tokens and user info"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: dict


class RefreshTokenRequest(BaseModel):
    """Request to refresh access token"""
    refresh_token: str


class TokenResponse(BaseModel):
    """Token response"""
    access_token: str
    token_type: str = "bearer"


class ChangePasswordRequest(BaseModel):
    """Request to change password"""
    old_password: str
    new_password: str


class ForgotPasswordRequest(BaseModel):
    """Request to initiate password reset"""
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    """Request to reset password with token"""
    token: str
    new_password: str


class MessageResponse(BaseModel):
    """Generic message response"""
    message: str


# Endpoints


@router.post("/login", response_model=LoginResponse)
async def login(
    request: Request,
    login_data: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    """
    Authenticate user and return access/refresh tokens.

    Process:
    1. Look up user in central registry to find their clinic
    2. Authenticate against the correct clinic database
    3. Generate JWT tokens with clinic_id embedded
    4. Frontend never knows or controls clinic_id

    Args:
        request: FastAPI request object
        login_data: Login credentials (username/email + password)

    Returns:
        Access token, refresh token, and user information

    Raises:
        HTTPException: 401 if authentication fails
    """
    # Extract IP address from request
    ip_address = request.client.host if request.client else None

    try:
        result = auth_service.login(
            username_or_email=login_data.username,
            password=login_data.password,
            ip_address=ip_address,
        )
        return LoginResponse(**result)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Authentication failed: {str(e)}"
        )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    request: Request,
    refresh_data: RefreshTokenRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    """
    Refresh access token using refresh token.

    Args:
        request: FastAPI request object
        refresh_data: Refresh token

    Returns:
        New access token

    Raises:
        HTTPException: 401 if refresh token is invalid
    """
    ip_address = request.client.host if request.client else None

    try:
        result = auth_service.refresh_access_token(refresh_data.refresh_token)

        # Log token refresh (extract user info from result if available)
        Logger.log(
            action=LogAction.TOKEN_REFRESHED,
            ip_address=ip_address,
            details={"success": True},
        )

        return TokenResponse(**result)

    except ValueError as e:
        Logger.log(
            action=LogAction.TOKEN_REFRESHED,
            ip_address=ip_address,
            severity=LogSeverity.WARNING,
            error=str(e),
            details={"success": False},
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Token refresh failed: {str(e)}"
        )


@router.post("/logout")
async def logout(
    request: Request, auth_context: AuthContext = Depends(get_current_auth_context)
):
    """
    Logout user.

    Note: JWT tokens are stateless, so logout is primarily handled client-side
    by removing the token. In Phase 2, we can implement token blacklisting if needed.

    Args:
        request: FastAPI request object
        auth_context: Current authenticated user

    Returns:
        Success message
    """
    # Log logout event
    ip_address = request.client.host if request.client else None
    Logger.auth_event(
        action=LogAction.LOGOUT,
        username=auth_context.username,
        clinic_id=auth_context.clinic_id,
        ip_address=ip_address,
        success=True,
    )

    # In a stateless JWT system, logout is handled by the client removing the token
    # Phase 2: Implement token blacklisting or revocation if needed
    return MessageResponse(message="Logged out successfully")


@router.get("/me")
async def get_current_user_info(
    auth_context: AuthContext = Depends(get_current_auth_context)
):
    """
    Get current authenticated user's information.
    
    Args:
        auth_context: Current authenticated user
        
    Returns:
        User information from auth context
    """
    return auth_context.to_dict()


@router.post("/validate-token")
async def validate_token(
    auth_context: AuthContext = Depends(get_current_auth_context)
):
    """
    Validate if the provided token is still valid.
    
    Args:
        auth_context: Authentication context (validates token)
        
    Returns:
        Success message with user info
    """
    return {
        "valid": True,
        "user": auth_context.to_dict()
    }


# Password Management Endpoints (Phase 2: Integrate with Firebase)

@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(request: ForgotPasswordRequest):
    """
    Initiate password reset process.
    
    Phase 2: This will integrate with Firebase password reset emails.
    
    Args:
        request: Email address to send reset link
        
    Returns:
        Success message
    """
    # Phase 2: Implement Firebase password reset email
    # For now, return a placeholder response
    return MessageResponse(
        message="If an account exists with this email, a password reset link has been sent."
    )


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(request: ResetPasswordRequest):
    """
    Reset password using reset token.
    
    Phase 2: This will integrate with Firebase password reset flow.
    
    Args:
        request: Reset token and new password
        
    Returns:
        Success message
    """
    # Phase 2: Implement Firebase password reset
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Password reset via email will be implemented in Phase 2 with Firebase"
    )


@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    http_request: Request,
    request: ChangePasswordRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    auth_service: AuthService = Depends(get_auth_service),
):
    """
    Change password for authenticated user.

    Args:
        http_request: FastAPI request object
        request: Old and new passwords
        auth_context: Current authenticated user

    Returns:
        Success message

    Raises:
        HTTPException: 400 if old password is incorrect
    """
    # Phase 1: Basic password change
    # This will be enhanced in Phase 2 with Firebase integration

    from app.database import get_db_session
    from app.repositories.user_repository import UserRepository
    from app.core.auth_core.jwt_handler import verify_password, get_password_hash
    from app.core.logging_core import LogSeverity

    ip_address = http_request.client.host if http_request.client else None
    clinic_db = get_db_session(auth_context.clinic_id)
    try:
        user_repo = UserRepository(clinic_db)
        user = user_repo.get(auth_context.user_id, auth_context.clinic_id)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        # Verify old password
        if not verify_password(request.old_password, user.hashed_password):
            Logger.log(
                action=LogAction.PASSWORD_CHANGED,
                user_id=auth_context.user_id,
                username=auth_context.username,
                clinic_id=auth_context.clinic_id,
                ip_address=ip_address,
                severity=LogSeverity.WARNING,
                error="Incorrect current password",
            )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Incorrect current password"
            )

        # Update password
        user.hashed_password = get_password_hash(request.new_password)
        clinic_db.commit()

        # Log successful password change
        Logger.log(
            action=LogAction.PASSWORD_CHANGED,
            user_id=auth_context.user_id,
            username=auth_context.username,
            clinic_id=auth_context.clinic_id,
            ip_address=ip_address,
        )

        return MessageResponse(message="Password changed successfully")

    finally:
        clinic_db.close()


# Phase 2: Google Sign-In Endpoint
@router.post("/google-signin")
async def google_signin():
    """
    Authenticate with Google Sign-In.
    
    Phase 2: This will integrate with Firebase Google authentication.
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Google Sign-In will be implemented in Phase 2 with Firebase"
    )
