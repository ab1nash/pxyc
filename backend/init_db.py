"""
Database initialization script
"""
import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import Base, engine, SessionLocal
from app.models.database_models import *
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
        from app.services.patient_service import PatientService
        from app.services.user_service import UserService
        from app.services.session_service import SessionService

        # Create services
        patient_service = PatientService(db)
        user_service = UserService(db)
        session_service = SessionService(db)

        # Create sample users
        admin_user = user_service.create_user(
            "default_clinic",
            {
                "username": "admin",
                "email": "admin@pxyc.com",
                "full_name": "System Administrator",
                "role": "admin",
                "hashed_password": "hashed_password_here",  # In real app, hash this
                "phone": "555-123-4567",
            },
        )

        doctor_user = user_service.create_user(
            "default_clinic",
            {
                "username": "dr_smith",
                "email": "dr.smith@pxyc.com",
                "full_name": "Dr. Jane Smith",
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
                "subscriber_id": "SUB987654",
                "relationship_to_subscriber": "self",
                "effective_date": "2025-01-01",
                "created_by": admin_user.id,
            },
        )

        # Add pre-authorizations
        patient_service.add_pre_authorization(
            patient1.id,
            "default_clinic",
            {
                "auth_number": "AUTH001",
                "service_type": "individual_therapy",
                "approved_sessions": 12,
                "used_sessions": 3,
                "start_date": "2024-01-01",
                "end_date": "2024-06-30",
                "payer_name": "Blue Cross Blue Shield",
            },
        )

        from datetime import datetime, timedelta

        patient_service.add_pre_authorization(
            patient3.id,
            "default_clinic",
            {
                "auth_number": "AUTH002",
                "service_type": "individual_therapy",
                "approved_sessions": 12,
                "used_sessions": 9,
                "start_date": (datetime.now() - timedelta(days=80)).strftime(
                    "%Y-%m-%d"
                ),
                "end_date": (datetime.now() + timedelta(days=10)).strftime("%Y-%m-%d"),
                "payer_name": "United Healthcare",
            },
        )

        # Create sample sessions
        from datetime import datetime, timedelta

        session1 = session_service.create_session(
            "default_clinic",
            {
                "patient_id": patient1.id,
                "doctor_id": doctor_user.id,
                "session_date": datetime.now() - timedelta(days=1),
                "duration": 50,
                "service_type": "individual_therapy",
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
                "service_type": "individual_therapy",
                "is_telehealth": True,
                "assessment": "Patient reports improvement in mood and sleep patterns. Continuing with current treatment approach.",
                "diagnosis": "Generalized anxiety disorder",
                "treatment_plan": "Continue bi-weekly therapy sessions with focus on relaxation techniques and cognitive restructuring.",
            },
        )

        print("✅ Sample data created successfully!")
        print(f"   - Created {admin_user.username} (admin)")
        print(f"   - Created {doctor_user.username} (doctor)")
        print(f"   - Created {patient1.first_name} {patient1.last_name} (patient)")
        print(f"   - Created {patient2.first_name} {patient2.last_name} (patient)")
        print(f"   - Created {patient3.first_name} {patient3.last_name} (patient)")
        print(f"   - Created 2 sample sessions")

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
