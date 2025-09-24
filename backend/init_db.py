import logging
import os
import sys
from datetime import datetime, timedelta
import argparse

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, Base, engine
from app.services.user_service import UserService
from app.services.patient_service import PatientService
from app.services.session_service import SessionService
from app.repositories.user_repository import UserRepository
from app.repositories.medical_code_repository import MedicalCodeRepository
from app.models.database_models import UserRole, ServiceType
from app.core.data_core.data_schema import Demographics, InsuranceInfo

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_db_tables():
    """Create all database tables."""
    try:
        logger.info("Creating database tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables created successfully.")
    except Exception as e:
        logger.error(f"❌ Error creating database tables: {e}")
        raise


def drop_db_tables():
    """Drop all database tables."""
    try:
        logger.info("Dropping all database tables...")
        Base.metadata.drop_all(bind=engine)
        logger.info("✅ Database tables dropped successfully.")
    except Exception as e:
        logger.error(f"❌ Error dropping database tables: {e}")
        raise


def init_db():
    db = SessionLocal()
    try:
        user_repo = UserRepository(db)
        # Check if there are any users in the database
        if user_repo.count(clinic_id="default_clinic") > 0:
            logger.info("Database already seeded. Skipping initialization.")
            return

        logger.info("Database is empty. Seeding with initial data...")

        # Provision essential data
        # 1. Create a default admin user
        user_service = UserService(db)

        # Get admin password from environment variable
        admin_password = os.getenv("DEFAULT_ADMIN_PASSWORD", "supersecretpassword")
        if admin_password == "supersecretpassword":
            logger.warning(
                "Using default admin password. Set DEFAULT_ADMIN_PASSWORD environment variable."
            )

        admin_user = user_service.create_user(
            "default_clinic",
            {
                "username": "admin",
                "email": "admin@pxyc.com",
                "full_name": "System Administrator",
                "role": "admin",
                "hashed_password": admin_password,
                "phone": "000-000-0000",
            },
        )
        logger.info(f"Created admin user: {admin_user.username}")

        doctor_user = user_service.create_user(
            "default_clinic",
            {
                "username": "drtaylor",
                "email": "drtaylor@pxyc.com",
                "full_name": "Dr. Evelyn Taylor",
                "role": "doctor",
                "hashed_password": admin_password,  # Using same password for simplicity
                "phone": "111-222-3333",
            },
        )
        logger.info(f"Created doctor user: {doctor_user.username}")

        # 2. Create some patients
        patient_service = PatientService(db)

        demographics1 = Demographics(
            first_name="John",
            last_name="Doe",
            date_of_birth="1985-05-20",
            gender="M",
            address="123 Main St",
            city="Anytown",
            state="CA",
            zip_code="90210",
            phone="555-123-4567",
            email="john.doe@email.com",
        )
        insurance1 = InsuranceInfo(
            policy_number="X123456789",
            group_number="G98765",
            insurance_name="Blue Cross Blue Shield",
            subscriber_id="S123456789",
            relationship_to_subscriber="self",
            effective_date="2023-01-01",
        )
        patient1_data = {
            **demographics1.dict(),
            **insurance1.dict(),
            "created_by": admin_user.id,
        }
        patient1 = patient_service.create_patient("default_clinic", patient1_data)

        logger.info(f"Created patient: {patient1.first_name} {patient1.last_name}")

        demographics2 = Demographics(
            first_name="Jane",
            last_name="Smith",
            date_of_birth="1992-11-15",
            gender="F",
            address="456 Oak Ave",
            city="Otherville",
            state="NY",
            zip_code="10001",
            phone="555-765-4321",
            email="jane.smith@email.com",
        )
        insurance2 = InsuranceInfo(
            policy_number="A987654321",
            group_number="G54321",
            insurance_name="Aetna",
            subscriber_id="S987654321",
            relationship_to_subscriber="self",
            effective_date="2022-01-01",
        )
        patient2_data = {
            **demographics2.dict(),
            **insurance2.dict(),
            "created_by": admin_user.id,
        }
        patient2 = patient_service.create_patient("default_clinic", patient2_data)

        logger.info(f"Created patient: {patient2.first_name} {patient2.last_name}")

        # Create additional patients with different pre-auth scenarios
        demographics3 = Demographics(
            first_name="Michael",
            last_name="Johnson",
            date_of_birth="1988-08-12",
            gender="M",
            address="789 Pine Rd",
            city="Springfield",
            state="FL",
            zip_code="33101",
            phone="555-987-6543",
            email="michael.johnson@email.com",
        )
        insurance3 = InsuranceInfo(
            policy_number="C555666777",
            group_number="G24680",
            insurance_name="Cigna Healthcare",
            subscriber_id="S555666777",
            relationship_to_subscriber="self",
            effective_date="2023-01-01",
        )
        patient3_data = {
            **demographics3.dict(),
            **insurance3.dict(),
            "created_by": admin_user.id,
        }
        patient3 = patient_service.create_patient("default_clinic", patient3_data)
        logger.info(f"Created patient: {patient3.first_name} {patient3.last_name}")

        demographics4 = Demographics(
            first_name="Sarah",
            last_name="Wilson",
            date_of_birth="1995-03-25",
            gender="F",
            address="321 Elm St",
            city="Riverside",
            state="CA",
            zip_code="92501",
            phone="555-456-7890",
            email="sarah.wilson@email.com",
        )
        insurance4 = InsuranceInfo(
            policy_number="U888999000",
            group_number="G97531",
            insurance_name="UnitedHealth Group",
            subscriber_id="S888999000",
            relationship_to_subscriber="self",
            effective_date="2024-01-01",
        )
        patient4_data = {
            **demographics4.dict(),
            **insurance4.dict(),
            "created_by": admin_user.id,
        }
        patient4 = patient_service.create_patient("default_clinic", patient4_data)
        logger.info(f"Created patient: {patient4.first_name} {patient4.last_name}")

        # Add pre-authorization details for all patients
        logger.info("Adding pre-authorization details...")

        # Patient 1 (John Doe) - Active pre-auth with some sessions used
        patient_service.add_pre_authorization(
            patient1.id,
            "default_clinic",
            {
                "auth_number": "AUTH001-2024",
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
                "auth_number": "AUTH002-2024",
                "service_type": ServiceType.INDIVIDUAL_THERAPY,
                "approved_sessions": 16,
                "used_sessions": 5,
                "start_date": "2024-02-01",
                "end_date": "2025-01-31",
                "payer_name": "Aetna",
                "is_active": True,
            },
        )

        # Patient 3 (Michael Johnson) - EXPIRED pre-auth
        patient_service.add_pre_authorization(
            patient3.id,
            "default_clinic",
            {
                "auth_number": "AUTH003-2023",
                "service_type": ServiceType.INDIVIDUAL_THERAPY,
                "approved_sessions": 10,
                "used_sessions": 8,
                "start_date": "2023-06-01",
                "end_date": "2024-05-31",  # Expired
                "payer_name": "Cigna Healthcare",
                "is_active": False,
            },
        )

        # Patient 4 (Sarah Wilson) - Pre-auth expiring in 10 days
        from datetime import datetime, timedelta

        expiring_date = (datetime.utcnow() + timedelta(days=10)).strftime("%Y-%m-%d")
        patient_service.add_pre_authorization(
            patient4.id,
            "default_clinic",
            {
                "auth_number": "AUTH004-2024",
                "service_type": ServiceType.INDIVIDUAL_THERAPY,
                "approved_sessions": 8,
                "used_sessions": 6,
                "start_date": "2024-09-01",
                "end_date": expiring_date,
                "payer_name": "UnitedHealth Group",
                "is_active": True,
            },
        )

        logger.info("✅ Pre-authorization details added for all patients")

        # 3. Create some sessions (appointments)
        session_service = SessionService(db)

        session1_data = {
            "patient_id": patient1.id,
            "doctor_id": doctor_user.id,
            "duration": 45,
            "service_type": ServiceType.INDIVIDUAL_THERAPY,
            "assessment": "Patient reports feelings of anxiety and stress related to work.",
            "diagnosis": "Generalized Anxiety Disorder (F41.1)",
            "treatment_plan": "Continue weekly cognitive behavioral therapy sessions. Patient to practice mindfulness exercises.",
            "session_date": datetime.utcnow() - timedelta(days=7),
            "cpt_code": "90834",
        }
        session1 = session_service.create_session("default_clinic", session1_data)
        logger.info(
            f"Created session for patient {patient1.id} on {session1.session_date}"
        )

        session2_data = {
            "patient_id": patient2.id,
            "doctor_id": doctor_user.id,
            "duration": 60,
            "service_type": ServiceType.INDIVIDUAL_THERAPY,
            "assessment": "Patient is making progress with coping mechanisms for depression.",
            "diagnosis": "Major Depressive Disorder, recurrent, moderate (F33.1)",
            "treatment_plan": "Explore underlying causes of recent depressive episode. Adjust medication if necessary.",
            "session_date": datetime.utcnow() - timedelta(days=5),
            "cpt_code": "90837",
        }
        session2 = session_service.create_session("default_clinic", session2_data)
        logger.info(
            f"Created session for patient {patient2.id} on {session2.session_date}"
        )

        session3_data = {
            "patient_id": patient1.id,
            "doctor_id": doctor_user.id,
            "duration": 45,
            "service_type": ServiceType.INDIVIDUAL_THERAPY,
            "assessment": "Follow-up session. Patient reports improvement in managing anxiety.",
            "diagnosis": "Generalized Anxiety Disorder (F41.1)",
            "treatment_plan": "Reinforce CBT techniques. Discussed strategies for handling workplace stressors.",
            "session_date": datetime.utcnow(),
            "cpt_code": "90834",
        }
        session3 = session_service.create_session("default_clinic", session3_data)
        logger.info(
            f"Created session for patient {patient1.id} on {session3.session_date}"
        )

        # Add sessions for the new patients
        session4_data = {
            "patient_id": patient3.id,
            "doctor_id": doctor_user.id,
            "duration": 50,
            "service_type": ServiceType.INDIVIDUAL_THERAPY,
            "assessment": "Patient struggling with work-life balance and stress management.",
            "diagnosis": "Adjustment Disorder with Mixed Anxiety and Depressed Mood (F43.23)",
            "treatment_plan": "Focus on stress reduction techniques and coping strategies for workplace challenges.",
            "session_date": datetime.utcnow() - timedelta(days=14),
            "cpt_code": "90834",
        }
        session4 = session_service.create_session("default_clinic", session4_data)
        logger.info(
            f"Created session for patient {patient3.id} on {session4.session_date}"
        )

        session5_data = {
            "patient_id": patient4.id,
            "doctor_id": doctor_user.id,
            "duration": 45,
            "service_type": ServiceType.INDIVIDUAL_THERAPY,
            "assessment": "Young adult presenting with academic stress and social anxiety.",
            "diagnosis": "Social Anxiety Disorder (F40.10)",
            "treatment_plan": "CBT approach focusing on exposure therapy and social skills development.",
            "session_date": datetime.utcnow() - timedelta(days=3),
            "cpt_code": "90834",
        }
        session5 = session_service.create_session("default_clinic", session5_data)
        logger.info(
            f"Created session for patient {patient4.id} on {session5.session_date}"
        )

        # 4. Populate medical codes
        medical_code_repo = MedicalCodeRepository(db)
        medical_code_repo.populate_initial_codes("default_clinic")
        logger.info("Populated initial medical codes.")

        logger.info("✅ Initial data populated successfully!")

    except Exception as e:
        logger.error(f"❌ Error populating initial data: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Initialize the Pxyc Database.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Drop all tables and re-initialize the database.",
    )
    args = parser.parse_args()

    logger.info("🚀 Initializing Pxyc Database...")
    if args.force:
        logger.warning("🚨 --force flag detected. Dropping all tables.")
        drop_db_tables()

    create_db_tables()
    init_db()
    logger.info("✅ Database initialization check complete!")
