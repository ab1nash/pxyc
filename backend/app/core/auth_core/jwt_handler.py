"""
JWT Token Handler

This module manages JWT token generation, validation, and refresh.
Tokens contain the clinic_id claim to enable proper database routing.

Phase 2 Note: Will integrate with Firebase ID token validation.
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
from passlib.context import CryptContext
import os
from dotenv import load_dotenv

load_dotenv()

# JWT Configuration
SECRET_KEY = os.getenv("JWT_SECRET", "your-secret-key-change-in-production-use-generate_secret_key.py")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))  # 1 hour
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))  # 7 days

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token.
    
    Args:
        data: Dictionary containing claims to encode in the token.
              Should include: user_id, username, email, clinic_id, role
        expires_delta: Optional custom expiration time
        
    Returns:
        Encoded JWT token string
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    })
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """
    Create a JWT refresh token.
    
    Args:
        data: Dictionary containing minimal claims (user_id, clinic_id)
        
    Returns:
        Encoded JWT refresh token string
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"
    })
    
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Verify and decode a JWT token.
    
    Args:
        token: JWT token string to verify
        
    Returns:
        Decoded token payload if valid, None if invalid
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Decode a JWT token without verification (for debugging).
    
    Args:
        token: JWT token string to decode
        
    Returns:
        Decoded token payload (unverified)
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], options={"verify_signature": False})
        return payload
    except JWTError:
        return None


def get_password_hash(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password string
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash.
    
    Args:
        plain_password: Plain text password to verify
        hashed_password: Hashed password to compare against
        
    Returns:
        True if password matches, False otherwise
    """
    return pwd_context.verify(plain_password, hashed_password)


def extract_clinic_id_from_token(token: str) -> Optional[str]:
    """
    Extract clinic_id from a JWT token.
    
    Args:
        token: JWT token string
        
    Returns:
        clinic_id if found in token, None otherwise
    """
    payload = verify_token(token)
    if payload:
        return payload.get("clinic_id")
    return None


def extract_user_id_from_token(token: str) -> Optional[str]:
    """
    Extract user_id from a JWT token.
    
    Args:
        token: JWT token string
        
    Returns:
        user_id if found in token, None otherwise
    """
    payload = verify_token(token)
    if payload:
        return payload.get("user_id")
    return None


def is_token_expired(token: str) -> bool:
    """
    Check if a JWT token is expired.
    
    Args:
        token: JWT token string
        
    Returns:
        True if token is expired, False if still valid
    """
    payload = decode_token(token)
    if not payload:
        return True
    
    exp = payload.get("exp")
    if not exp:
        return True
    
    return datetime.utcnow() > datetime.fromtimestamp(exp)


# Phase 2: Firebase Integration Hooks
def validate_firebase_token(firebase_token: str) -> Optional[Dict[str, Any]]:
    """
    Validate a Firebase ID token.
    
    Phase 2 Implementation: Will use Firebase Admin SDK to validate token.
    
    Args:
        firebase_token: Firebase ID token string
        
    Returns:
        Decoded token payload if valid, None if invalid
    """
    # TODO: Implement in Phase 2
    # from firebase_admin import auth
    # try:
    #     decoded_token = auth.verify_id_token(firebase_token)
    #     return decoded_token
    # except Exception as e:
    #     return None
    raise NotImplementedError("Firebase integration pending - Phase 2")

