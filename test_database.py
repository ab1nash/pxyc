"""
Test script to verify database setup and basic functionality
"""
import sys
import os

# Add the backend directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def test_database_connection():
    """Test database connection and table creation"""
    print("🧪 Testing database connection...")
    
    try:
        from backend.app.database import create_tables, engine
        from backend.app.models.database_models import *
        
        # Create tables
        create_tables()
        print("✅ Database tables created successfully!")
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute("SELECT 1")
            print("✅ Database connection successful!")
        
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_repositories():
    """Test repository functionality"""
    print("\n🧪 Testing repositories...")
    
    try:
        from backend.app.database import SessionLocal
        from backend.app.repositories.patient_repository import PatientRepository
        from backend.app.repositories.medical_code_repository import MedicalCodeRepository
        
        db = SessionLocal()
        
        # Test patient repository
        patient_repo = PatientRepository(db)
        print("✅ Patient repository created successfully!")
        
        # Test medical code repository
        medical_code_repo = MedicalCodeRepository(db)
        print("✅ Medical code repository created successfully!")
        
        # Test populating initial codes
        medical_code_repo.populate_initial_codes("test_clinic")
        print("✅ Initial medical codes populated successfully!")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ Repository test failed: {e}")
        return False

def test_services():
    """Test service layer functionality"""
    print("\n🧪 Testing services...")
    
    try:
        from backend.app.database import SessionLocal
        from backend.app.services.patient_service import PatientService
        from backend.app.services.medical_code_service import MedicalCodeService
        
        db = SessionLocal()
        
        # Test patient service
        patient_service = PatientService(db)
        print("✅ Patient service created successfully!")
        
        # Test medical code service
        medical_code_service = MedicalCodeService(db)
        print("✅ Medical code service created successfully!")
        
        # Test CPT code suggestion
        suggested_code = medical_code_service.suggest_cpt_code_for_duration("test_clinic", 50, "CA")
        print(f"✅ CPT code suggestion working: {suggested_code.code if suggested_code else 'None'}")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ Service test failed: {e}")
        return False

def test_api_endpoints():
    """Test API endpoint creation"""
    print("\n🧪 Testing API endpoints...")
    
    try:
        from backend.app.api import patients, sessions, claims, users, medical_codes
        print("✅ All API modules imported successfully!")
        
        # Check if routers are defined
        assert hasattr(patients, 'router'), "Patients router not found"
        assert hasattr(sessions, 'router'), "Sessions router not found"
        assert hasattr(claims, 'router'), "Claims router not found"
        assert hasattr(users, 'router'), "Users router not found"
        assert hasattr(medical_codes, 'router'), "Medical codes router not found"
        
        print("✅ All API routers found!")
        return True
        
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Pxyc Database Tests")
    print("=" * 50)
    
    tests = [
        test_database_connection,
        test_repositories,
        test_services,
        test_api_endpoints
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Database setup is working correctly.")
        print("\nNext steps:")
        print("1. Run: cd backend && python init_db.py")
        print("2. Run: cd backend && python main.py")
        print("3. Visit: http://localhost:8000/docs")
    else:
        print("❌ Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
