"""
Database initialization script
"""
import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add the backend directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import Base, engine, SessionLocal
from app.models.database_models import UserRole, ServiceType
from app.repositories.medical_code_repository import MedicalCodeRepository


def create_tables():
    """Create all database tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully!")


def populate_initial_data():
    """Populate initial data for the system"""
    print("Populating initial data...")
    
    db = SessionLocal()
    try:
        # Create medical code repository
        medical_code_repo = MedicalCodeRepository(db)
        
        # Populate medical codes for default clinic
        medical_code_repo.populate_initial_codes("default_clinic")
        
        print("✅ Initial data populated successfully!")
        
    except Exception as e:
        print(f"❌ Error populating initial data: {e}")
        db.rollback()
    finally:
        db.close()


def create_sample_data():
    """Create sample data for testing"""
    print("Creating sample data...")

    db = SessionLocal()
    try:
        from datetime import datetime, timedelta
        from app.services.patient_service import PatientService
        from app.services.user_service import UserService
        from app.services.session_service import SessionService

        # Create services
        patient_service = PatientService(db)
        user_service = UserService(db)
        session_service = SessionService(db)

        # Create sample users (check if they exist first)
        from app.repositories.user_repository import UserRepository

        user_repo = UserRepository(db)

        # Try to get existing admin user, create if doesn't exist
        admin_user = user_repo.get_by_username("test_admin", "default_clinic")
        if not admin_user:
            admin_user = user_service.create_user(
                "default_clinic",
                {
                    "username": "test_admin",
                    "email": "test.admin@pxyc.com",
                    "full_name": "Test System Administrator",
                    "role": "admin",
                    "hashed_password": "hashed_password_here",  # In real app, hash this
                    "phone": "555-123-4567",
                },
            )

        # Try to get existing doctor user, create if doesn't exist
        doctor_user = user_repo.get_by_username("test_dr_smith", "default_clinic")
        if not doctor_user:
            doctor_user = user_service.create_user(
                "default_clinic",
                {
                    "username": "test_dr_smith",
                    "email": "test.dr.smith@pxyc.com",
                    "full_name": "Dr. Jane Smith (Test)",
                    "role": "doctor",
                    "hashed_password": "hashed_password_here",
                    "phone": "555-123-4568",
                    "license_number": "MD123456",
                    "specialization": "Clinical Psychology",
                },
            )

        # Create sample patients
        patient1 = patient_service.create_patient(
            "default_clinic",
            {
                "first_name": "John",
                "last_name": "Doe",
                "date_of_birth": "1985-03-15",
                "gender": "M",
                "phone": "555-123-4567",
                "email": "john.doe@email.com",
                "address": "123 Main St",
                "city": "Anytown",
                "state": "CA",
                "zip_code": "12345",
                "insurance_name": "Blue Cross Blue Shield",
                "policy_number": "BC123456789",
                "group_number": "GRP98765",
                "subscriber_id": "SUB123456",
                "relationship_to_subscriber": "self",
                "effective_date": "2024-01-01",
                "created_by": admin_user.id,
            },
        )

        patient2 = patient_service.create_patient(
            "default_clinic",
            {
                "first_name": "Jane",
                "last_name": "Smith",
                "date_of_birth": "1990-07-22",
                "gender": "F",
                "phone": "555-123-4569",
                "email": "jane.smith@email.com",
                "address": "456 Oak Ave",
                "city": "Somewhere",
                "state": "NY",
                "zip_code": "67890",
                "insurance_name": "Aetna",
                "policy_number": "AET987654321",
                "group_number": "GRP54321",
                "subscriber_id": "SUB789012",
                "relationship_to_subscriber": "self",
                "effective_date": "2024-01-01",
                "created_by": admin_user.id,
            },
        )

        patient3 = patient_service.create_patient(
            "default_clinic",
            {
                "first_name": "Emily",
                "last_name": "Williams",
                "date_of_birth": "1992-11-08",
                "gender": "F",
                "phone": "555-987-6543",
                "email": "emily.williams@email.com",
                "address": "789 Pine St",
                "city": "Another place",
                "state": "TX",
                "zip_code": "54321",
                "insurance_name": "United Healthcare",
                "policy_number": "UHC123456789",
                "group_number": "GRP13579",
                "subscriber_id": "SUB987654",
                "relationship_to_subscriber": "self",
                "effective_date": "2025-01-01",
                "created_by": admin_user.id,
            },
        )

        # Add more test patients with different pre-auth scenarios
        patient4 = patient_service.create_patient(
            "default_clinic",
            {
                "first_name": "Michael",
                "last_name": "Johnson",
                "date_of_birth": "1988-08-12",
                "gender": "M",
                "phone": "555-321-6547",
                "email": "michael.johnson.test@email.com",
                "address": "789 Pine Rd",
                "city": "Springfield",
                "state": "FL",
                "zip_code": "33101",
                "insurance_name": "Cigna Healthcare",
                "policy_number": "CIG555666777",
                "group_number": "GRP24680",
                "subscriber_id": "SUB555666",
                "relationship_to_subscriber": "self",
                "effective_date": "2023-01-01",
                "created_by": admin_user.id,
            },
        )

        patient5 = patient_service.create_patient(
            "default_clinic",
            {
                "first_name": "Sarah",
                "last_name": "Wilson",
                "date_of_birth": "1995-03-25",
                "gender": "F",
                "phone": "555-456-7890",
                "email": "sarah.wilson.test@email.com",
                "address": "321 Elm St",
                "city": "Riverside",
                "state": "CA",
                "zip_code": "92501",
                "insurance_name": "UnitedHealth Group",
                "policy_number": "UHG888999000",
                "group_number": "GRP97531",
                "subscriber_id": "SUB888999",
                "relationship_to_subscriber": "self",
                "effective_date": "2024-01-01",
                "created_by": admin_user.id,
            },
        )

        # Add pre-authorizations with different scenarios
        # Patient 1 (John Doe) - Active pre-auth with some sessions used
        patient_service.add_pre_authorization(
            patient1.id,
            "default_clinic",
            {
                "auth_number": "TEST-AUTH001-2024",
                "service_type": ServiceType.INDIVIDUAL_THERAPY,
                "approved_sessions": 12,
                "used_sessions": 3,
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "payer_name": "Blue Cross Blue Shield",
                "is_active": True,
            },
        )

        # Patient 2 (Jane Smith) - Active pre-auth with more sessions available
        patient_service.add_pre_authorization(
            patient2.id,
            "default_clinic",
            {
                "auth_number": "TEST-AUTH002-2024",
                "service_type": ServiceType.INDIVIDUAL_THERAPY,
                "approved_sessions": 16,
                "used_sessions": 5,
                "start_date": "2024-02-01",
                "end_date": "2025-01-31",
                "payer_name": "Aetna",
                "is_active": True,
            },
        )

        # Patient 3 (Emily Williams) - Pre-auth expiring in 10 days
        expiring_date = (datetime.now() + timedelta(days=10)).strftime("%Y-%m-%d")
        patient_service.add_pre_authorization(
            patient3.id,
            "default_clinic",
            {
                "auth_number": "TEST-AUTH003-2024",
                "service_type": ServiceType.INDIVIDUAL_THERAPY,
                "approved_sessions": 12,
                "used_sessions": 9,
                "start_date": "2024-09-01",
                "end_date": expiring_date,
                "payer_name": "United Healthcare",
                "is_active": True,
            },
        )

        # Patient 4 (Michael Johnson) - EXPIRED pre-auth
        patient_service.add_pre_authorization(
            patient4.id,
            "default_clinic",
            {
                "auth_number": "TEST-AUTH004-2023",
                "service_type": ServiceType.INDIVIDUAL_THERAPY,
                "approved_sessions": 10,
                "used_sessions": 8,
                "start_date": "2023-06-01",
                "end_date": "2024-05-31",  # Expired
                "payer_name": "Cigna Healthcare",
                "is_active": False,
            },
        )

        # Patient 5 (Sarah Wilson) - Active pre-auth with few sessions remaining
        patient_service.add_pre_authorization(
            patient5.id,
            "default_clinic",
            {
                "auth_number": "TEST-AUTH005-2024",
                "service_type": ServiceType.INDIVIDUAL_THERAPY,
                "approved_sessions": 8,
                "used_sessions": 6,
                "start_date": "2024-08-01",
                "end_date": "2025-07-31",
                "payer_name": "UnitedHealth Group",
                "is_active": True,
            },
        )

        # Create sample sessions
        session1 = session_service.create_session(
            "default_clinic",
            {
                "patient_id": patient1.id,
                "doctor_id": doctor_user.id,
                "session_date": datetime.now() - timedelta(days=1),
                "duration": 50,
                "service_type": ServiceType.INDIVIDUAL_THERAPY,
                "is_telehealth": False,
                "assessment": "Patient presents with symptoms of anxiety and depression. Reports difficulty sleeping and concentrating.",
                "diagnosis": "Major depressive disorder, single episode, moderate",
                "treatment_plan": "Continue weekly individual therapy sessions focusing on CBT techniques for anxiety management.",
            },
        )

        session2 = session_service.create_session(
            "default_clinic",
            {
                "patient_id": patient2.id,
                "doctor_id": doctor_user.id,
                "session_date": datetime.now() - timedelta(days=2),
                "duration": 60,
                "service_type": ServiceType.INDIVIDUAL_THERAPY,
                "is_telehealth": True,
                "assessment": "Patient reports improvement in mood and sleep patterns. Continuing with current treatment approach.",
                "diagnosis": "Generalized anxiety disorder",
                "treatment_plan": "Continue bi-weekly therapy sessions with focus on relaxation techniques and cognitive restructuring.",
            },
        )

        # Add sessions for the new patients
        session3 = session_service.create_session(
            "default_clinic",
            {
                "patient_id": patient4.id,
                "doctor_id": doctor_user.id,
                "session_date": datetime.now() - timedelta(days=14),
                "duration": 50,
                "service_type": ServiceType.INDIVIDUAL_THERAPY,
                "is_telehealth": False,
                "assessment": "Patient struggling with work-life balance and stress management. Previous therapy sessions noted in expired pre-auth.",
                "diagnosis": "Adjustment Disorder with Mixed Anxiety and Depressed Mood (F43.23)",
                "treatment_plan": "Focus on stress reduction techniques and coping strategies for workplace challenges. Needs new pre-authorization for continued treatment.",
            },
        )

        session4 = session_service.create_session(
            "default_clinic",
            {
                "patient_id": patient5.id,
                "doctor_id": doctor_user.id,
                "session_date": datetime.now() - timedelta(days=3),
                "duration": 45,
                "service_type": ServiceType.INDIVIDUAL_THERAPY,
                "is_telehealth": False,
                "assessment": "Young adult presenting with academic stress and social anxiety. Making good progress with current treatment plan.",
                "diagnosis": "Social Anxiety Disorder (F40.10)",
                "treatment_plan": "CBT approach focusing on exposure therapy and social skills development. Continue weekly sessions.",
            },
        )

        print("✅ Sample data created successfully!")
        print(f"   - Created {admin_user.username} (admin)")
        print(f"   - Created {doctor_user.username} (doctor)")
        print(f"   - Created {patient1.first_name} {patient1.last_name} (patient)")
        print(f"   - Created {patient2.first_name} {patient2.last_name} (patient)")
        print(f"   - Created {patient3.first_name} {patient3.last_name} (patient)")
        print(f"   - Created {patient4.first_name} {patient4.last_name} (patient)")
        print(f"   - Created {patient5.first_name} {patient5.last_name} (patient)")
        print(f"   - Created 4 sample sessions")
        print(f"   - Added 5 pre-authorizations with different scenarios")

    except Exception as e:
        import traceback

        traceback.print_exc()
        print(f"❌ Error creating sample data: {e}")
        db.rollback()
    finally:
        db.close()


def main():
    """Main initialization function"""
    print("🚀 Initializing Pxyc Database...")
    print("=" * 50)

    # Create tables
    create_tables()

    # Populate initial data
    populate_initial_data()

    # Create sample data
    create_sample_data()

    print("=" * 50)
    print("✅ Database initialization complete!")
    print("\nYou can now start the application with: python main.py")


if __name__ == "__main__":
    main()
