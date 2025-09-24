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
from app.models.database_models import UserRole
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
        patient1_data = {
            "demographics": Demographics(
                first_name="John",
                last_name="Doe",
                date_of_birth="1985-05-20",
                gender="M",
                address="123 Main St, Anytown",
                state="CA",
                zip_code="90210",
                phone="555-123-4567",
                email="john.doe@email.com",
            ),
            "insurance": InsuranceInfo(
                provider="Blue Cross Blue Shield",
                policy_number="X123456789",
                group_number="G98765",
                is_active=True,
                insurance_name="Blue Cross Blue Shield",
                subscriber_id="S123456789",
                relationship_to_subscriber="Self",
                effective_date="2023-01-01",
            ),
            "clinic_id": "default_clinic",
        }
        patient1 = patient_service.create_patient("default_clinic", patient1_data)
        logger.info(
            f"Created patient: {patient1.demographics.first_name} {patient1.demographics.last_name}"
        )

        patient2_data = {
            "demographics": Demographics(
                first_name="Jane",
                last_name="Smith",
                date_of_birth="1992-11-15",
                gender="F",
                address="456 Oak Ave, Otherville",
                state="NY",
                zip_code="10001",
                phone="555-765-4321",
                email="jane.smith@email.com",
            ),
            "insurance": InsuranceInfo(
                provider="Aetna",
                policy_number="A987654321",
                group_number="G54321",
                is_active=True,
                insurance_name="Aetna",
                subscriber_id="S987654321",
                relationship_to_subscriber="Self",
                effective_date="2022-01-01",
            ),
            "clinic_id": "default_clinic",
        }
        patient2 = patient_service.create_patient("default_clinic", patient2_data)
        logger.info(
            f"Created patient: {patient2.demographics.first_name} {patient2.demographics.last_name}"
        )

        # 3. Create some sessions (appointments)
        session_service = SessionService(db)

        session1_data = {
            "patient_id": patient1.id,
            "doctor_id": doctor_user.id,
            "duration": 45,
            "assessment": "Patient reports feelings of anxiety and stress related to work.",
            "diagnosis": "Generalized Anxiety Disorder (F41.1)",
            "treatment_plan": "Continue weekly cognitive behavioral therapy sessions. Patient to practice mindfulness exercises.",
            "session_date": datetime.utcnow() - timedelta(days=7),
            "cpt_code": "90834",
            "clinic_id": "default_clinic",
        }
        session1 = session_service.create_session("default_clinic", session1_data)
        logger.info(
            f"Created session for patient {patient1.id} on {session1.session_date}"
        )

        session2_data = {
            "patient_id": patient2.id,
            "doctor_id": doctor_user.id,
            "duration": 60,
            "assessment": "Patient is making progress with coping mechanisms for depression.",
            "diagnosis": "Major Depressive Disorder, recurrent, moderate (F33.1)",
            "treatment_plan": "Explore underlying causes of recent depressive episode. Adjust medication if necessary.",
            "session_date": datetime.utcnow() - timedelta(days=5),
            "cpt_code": "90837",
            "clinic_id": "default_clinic",
        }
        session2 = session_service.create_session("default_clinic", session2_data)
        logger.info(
            f"Created session for patient {patient2.id} on {session2.session_date}"
        )

        session3_data = {
            "patient_id": patient1.id,
            "doctor_id": doctor_user.id,
            "duration": 45,
            "assessment": "Follow-up session. Patient reports improvement in managing anxiety.",
            "diagnosis": "Generalized Anxiety Disorder (F41.1)",
            "treatment_plan": "Reinforce CBT techniques. Discussed strategies for handling workplace stressors.",
            "session_date": datetime.utcnow(),
            "cpt_code": "90834",
            "clinic_id": "default_clinic",
        }
        session3 = session_service.create_session("default_clinic", session3_data)
        logger.info(
            f"Created session for patient {patient1.id} on {session3.session_date}"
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
