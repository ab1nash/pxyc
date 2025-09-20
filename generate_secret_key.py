#!/usr/bin/env python3
"""
Generate a secure secret key for the Pxyc application
"""
import secrets
import string

def generate_secret_key(length=32):
    """Generate a cryptographically secure secret key"""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def generate_jwt_secret(length=64):
    """Generate a JWT-specific secret key"""
    return secrets.token_urlsafe(length)

if __name__ == "__main__":
    print("🔐 Generating Secret Keys for Pxyc")
    print("=" * 50)
    
    # Generate main secret key
    secret_key = generate_secret_key(32)
    print(f"SECRET_KEY={secret_key}")
    
    # Generate JWT secret
    jwt_secret = generate_jwt_secret(64)
    print(f"JWT_SECRET={jwt_secret}")
    
    print("\n📝 Add these to your .env file:")
    print("=" * 50)
    print(f"SECRET_KEY={secret_key}")
    print(f"JWT_SECRET={jwt_secret}")
    print(f"ALGORITHM=HS256")
    print(f"ACCESS_TOKEN_EXPIRE_MINUTES=30")
    
    print("\n⚠️  IMPORTANT SECURITY NOTES:")
    print("- Keep these keys secret and never commit them to version control")
    print("- Use different keys for development, staging, and production")
    print("- Rotate keys regularly in production")
    print("- Store production keys in secure environment variables")
