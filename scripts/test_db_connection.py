#!/usr/bin/env python3
"""
Test script to verify database connection string construction
without actually connecting to the database.

Run from project root: python scripts/test_db_connection.py
"""
import os
import sys
from pathlib import Path
from urllib.parse import quote_plus

# Add backend directory to Python path
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

# IMPORTANT: Set environment variables BEFORE importing any modules
# This simulates the production Cloud Run environment where:
# - No .env file exists
# - Only individual env vars are set (not METADATA_DB_URL)
# - Passwords come from Secret Manager

os.environ["METADATA_DB_USER"] = "metadata_user"
os.environ["METADATA_DB_PASSWORD"] = "test_password_123"
os.environ["METADATA_DB_NAME"] = "pxyc_metadata"
os.environ["DB_SOCKET_DIR"] = "/cloudsql"
os.environ["INSTANCE_CONNECTION_NAME"] = "pxyc-prod:us-central1:pxyc-prod-2"
os.environ["DB_USER"] = "pxyc_app_user"
os.environ["DB_PASSWORD"] = "test_clinic_password"

# Override METADATA_DB_URL from .env file (load_dotenv won't override existing vars)
# In production, this won't exist, so the code will construct it from components
os.environ["METADATA_DB_URL"] = ""

def mask_password_in_url(url: str) -> str:
    """Mask password in database URL for safe printing"""
    import re
    # Match password between :// and @ or between : and @
    return re.sub(r'(:\/\/[^:]+:)([^@]+)(@)', r'\1****\3', url)

def test_metadata_db_url():
    """Test metadata database URL construction"""
    # Import after setting env vars
    from app.metadata_db import METADATA_DB_URL, get_metadata_db_url
    
    url = METADATA_DB_URL
    masked_url = mask_password_in_url(url)
    
    print("🔍 Testing Metadata Database URL Construction")
    print("=" * 60)
    print(f"Generated URL: {masked_url}")
    print("=" * 60)
    
    # Verify the URL contains all required components
    checks = {
        "Has username": "metadata_user" in url,
        "Has password": "test_password_123" in url or quote_plus("test_password_123") in url,
        "Has database name": "pxyc_metadata" in url,
        "Has socket path": "/cloudsql" in url,
        "Has instance connection": "pxyc-prod:us-central1:pxyc-prod-2" in url,
        "Uses psycopg2": "postgresql+psycopg2://" in url,
    }
    
    print("\n✅ Verification Checks:")
    for check, passed in checks.items():
        status = "✅" if passed else "❌"
        print(f"  {status} {check}")
    
    all_passed = all(checks.values())
    if all_passed:
        print("\n🎉 All checks passed! Connection string looks good.")
    else:
        print("\n❌ Some checks failed. Please review the connection string.")
    
    return all_passed


def test_clinic_db_url():
    """Test clinic database URL construction"""
    from app.clinic_config import get_clinic_config
    
    config = get_clinic_config()
    
    print("\n\n🔍 Testing Clinic Database URL Construction")
    print("=" * 60)
    
    # Test a few clinic databases
    test_clinics = ["pine_valley_clinic", "oakwood_behavioral", "default_clinic"]
    
    all_passed = True
    for clinic_id in test_clinics:
        url = config.get_database_url(clinic_id)
        if url:
            masked_url = mask_password_in_url(url)
            print(f"\n📍 Clinic: {clinic_id}")
            print(f"   URL: {masked_url}")
            
            # Basic checks
            has_password = "test_clinic_password" in url or quote_plus("test_clinic_password") in url
            has_socket = "/cloudsql" in url
            
            if has_password and has_socket:
                print(f"   ✅ Looks good")
            else:
                print(f"   ❌ Missing password or socket path")
                all_passed = False
        else:
            print(f"\n❌ Clinic: {clinic_id} - No URL generated")
            all_passed = False
    
    print("=" * 60)
    if all_passed:
        print("\n🎉 All clinic database URLs look good!")
    else:
        print("\n❌ Some clinic database URLs have issues.")
    
    return all_passed


if __name__ == "__main__":
    print("🧪 Database Connection String Test\n")
    
    # Test both database types
    metadata_ok = test_metadata_db_url()
    clinic_ok = test_clinic_db_url()
    
    print("\n" + "=" * 60)
    print("📊 Final Results:")
    print("=" * 60)
    print(f"  Metadata DB: {'✅ PASS' if metadata_ok else '❌ FAIL'}")
    print(f"  Clinic DBs:  {'✅ PASS' if clinic_ok else '❌ FAIL'}")
    
    if metadata_ok and clinic_ok:
        print("\n✅ All tests passed! The fix should work in production.")
        exit(0)
    else:
        print("\n❌ Some tests failed. Please review the changes.")
        exit(1)
