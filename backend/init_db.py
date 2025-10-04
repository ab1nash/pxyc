import logging
import os
import sys
from datetime import datetime, timedelta
import argparse

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import (
    get_engine,
    get_db_session,
    create_tables as create_tables_for_clinic,
    drop_tables as drop_tables_for_clinic,
    Base,
)
from app.clinic_config import get_clinic_config
from app.services.user_service import UserService
from app.services.patient_service import PatientService
from app.services.session_service import SessionService
from app.repositories.user_repository import UserRepository
from app.repositories.medical_code_repository import MedicalCodeRepository
from app.models.database_models import UserRole
from app.core.data_core.data_schema import Demographics, InsuranceInfo

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def add_riverside_wellness_sample_data(clinic_id: str):
    """
    Add additional sample data specifically for Riverside Wellness clinic.
    This provides more comprehensive test data for the Riverside Wellness clinic.

    Args:
        clinic_id: The clinic identifier (should be 'riverside_wellness')
    """
    if clinic_id != "riverside_wellness":
        return

    logger.info("Adding additional sample data for Riverside Wellness...")

    # Since we use the same base data from init_db for all clinics,
    # Riverside Wellness already has sufficient sample data
    # This function can be expanded in the future if clinic-specific data is needed
    logger.info("✅ Riverside Wellness uses standard sample data")


def create_db_tables(clinic_id: str = "default_clinic"):
    """
    Create all database tables for a specific clinic.

    Args:
        clinic_id: The clinic identifier
    """
    try:
        logger.info(f"Creating database tables for clinic: {clinic_id}...")
        create_tables_for_clinic(clinic_id)
        logger.info(f"✅ Database tables created successfully for {clinic_id}.")
    except Exception as e:
        logger.error(f"❌ Error creating database tables for {clinic_id}: {e}")
        raise


def drop_db_tables(clinic_id: str = "default_clinic"):
    """
    Drop all database tables for a specific clinic.
    Also cleans up central registry entries for this clinic.

    Args:
        clinic_id: The clinic identifier
    """
    # Clean up central registry entries for this clinic
    from app.metadata_db import get_metadata_session
    from app.repositories.user_registry_repository import UserRegistryRepository

    metadata_db = get_metadata_session()
    try:
        registry_repo = UserRegistryRepository(metadata_db)
        # Get all users for this clinic
        clinic_users = registry_repo.get_by_clinic(clinic_id)
        for user in clinic_users:
            registry_repo.delete(user.username)
        logger.info(
            f"✅ Cleaned up {len(clinic_users)} registry entries for {clinic_id}"
        )
    except Exception as e:
        logger.warning(
            f"⚠️  Warning: Could not clean up registry entries for {clinic_id}: {e}"
        )
    finally:
        metadata_db.close()

    # Drop clinic database tables
    try:
        logger.info(f"Dropping all database tables for clinic: {clinic_id}...")
        drop_tables_for_clinic(clinic_id)
        logger.info(f"✅ Database tables dropped successfully for {clinic_id}.")
    except Exception as e:
        logger.error(f"❌ Error dropping database tables for {clinic_id}: {e}")
        raise


def init_db(clinic_id: str = "default_clinic"):
    """
    Initialize database with sample data for a specific clinic.

    Args:
        clinic_id: The clinic identifier (used to connect to the right DB)
    """
    db = get_db_session(clinic_id)
    try:
        user_repo = UserRepository(db)
        # Check if there are any users in the database
        # Since we're already connected to the clinic's DB, we just use the default clinic_id
        if user_repo.count(clinic_id=clinic_id) > 0:
            logger.info(
                f"Database for {clinic_id} already seeded. Skipping initialization."
            )
            return

        logger.info(f"Database for {clinic_id} is empty. Seeding with initial data...")

        # Provision essential data
        # 1. Create a default admin user
        user_service = UserService(db)

        # Use hardcoded default password for development
        admin_password = "admin123"
        logger.info("Using development default password: admin123")

        # Within each clinic DB, we still store the clinic_id for data integrity
        # Use simple 'admin' for default_clinic, prefixed for others
        admin_username = (
            "admin" if clinic_id == "default_clinic" else f"admin_{clinic_id}"
        )
        admin_email = f"admin@{clinic_id}.com"

        try:
            admin_user = user_service.create_user(
                clinic_id,
                {
                    "username": admin_username,
                    "email": admin_email,
                    "full_name": "System Administrator",
                    "role": "admin",
                    "hashed_password": admin_password,
                    "phone": "000-000-0000",
                },
            )
            logger.info(f"Created admin user: {admin_user.username}")
        except ValueError as e:
            if "already exists" in str(e):
                logger.info(
                    f"Admin user '{admin_username}' already exists, skipping creation"
                )
                # Get the existing admin user
                admin_user = user_service.get_user_by_username(
                    admin_username, clinic_id
                )
                if not admin_user:
                    logger.error(
                        f"Admin user '{admin_username}' should exist but was not found"
                    )
                    raise
            else:
                logger.error(f"Error creating admin user: {e}")
                raise

        # Use simple 'drtaylor' for default_clinic, prefixed for others
        doctor_username = (
            "drtaylor" if clinic_id == "default_clinic" else f"drtaylor_{clinic_id}"
        )
        doctor_email = f"drtaylor@{clinic_id}.com"

        try:
            doctor_user = user_service.create_user(
                clinic_id,
                {
                    "username": doctor_username,
                    "email": doctor_email,
                    "full_name": "Dr. Evelyn Taylor",
                    "role": "doctor",
                    "hashed_password": admin_password,  # Using same password for simplicity
                    "phone": "111-222-3333",
                },
            )
            logger.info(f"Created doctor user: {doctor_user.username}")
        except ValueError as e:
            if "already exists" in str(e):
                logger.info(
                    f"Doctor user '{doctor_username}' already exists, skipping creation"
                )
                # Get the existing doctor user
                doctor_user = user_service.get_user_by_username(
                    doctor_username, clinic_id
                )
                if not doctor_user:
                    logger.error(
                        f"Doctor user '{doctor_username}' should exist but was not found"
                    )
                    raise
            else:
                logger.error(f"Error creating doctor user: {e}")
                raise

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
        patient1 = patient_service.create_patient(clinic_id, patient1_data)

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
        patient2 = patient_service.create_patient(clinic_id, patient2_data)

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
        patient3 = patient_service.create_patient(clinic_id, patient3_data)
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
        patient4 = patient_service.create_patient(clinic_id, patient4_data)
        logger.info(f"Created patient: {patient4.first_name} {patient4.last_name}")

        # Add pre-authorization details for all patients
        logger.info("Adding pre-authorization details...")

        # Patient 1 (John Doe) - Active pre-auth with some sessions used
        patient_service.add_pre_authorization(
            patient1.id,
            clinic_id,
            {
                "auth_number": "AUTH001-2024",
                "service_type": "Individual Therapy",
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
            clinic_id,
            {
                "auth_number": "AUTH002-2024",
                "service_type": "Individual Therapy",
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
            clinic_id,
            {
                "auth_number": "AUTH003-2023",
                "service_type": "Individual Therapy",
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
            clinic_id,
            {
                "auth_number": "AUTH004-2024",
                "service_type": "Individual Therapy",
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
            "service_type": "Individual Therapy",
            "assessment": "Patient reports feelings of anxiety and stress related to work.",
            "diagnosis": "Generalized Anxiety Disorder (F41.1)",
            "treatment_plan": "Continue weekly cognitive behavioral therapy sessions. Patient to practice mindfulness exercises.",
            "session_date": datetime.utcnow() - timedelta(days=7),
            "cpt_code": "90834",
        }
        session1 = session_service.create_session(clinic_id, session1_data)
        logger.info(
            f"Created session for patient {patient1.id} on {session1.session_date}"
        )

        session2_data = {
            "patient_id": patient2.id,
            "doctor_id": doctor_user.id,
            "duration": 60,
            "service_type": "Individual Therapy",
            "assessment": "Patient is making progress with coping mechanisms for depression.",
            "diagnosis": "Major Depressive Disorder, recurrent, moderate (F33.1)",
            "treatment_plan": "Explore underlying causes of recent depressive episode. Adjust medication if necessary.",
            "session_date": datetime.utcnow() - timedelta(days=5),
            "cpt_code": "90837",
        }
        session2 = session_service.create_session(clinic_id, session2_data)
        logger.info(
            f"Created session for patient {patient2.id} on {session2.session_date}"
        )

        session3_data = {
            "patient_id": patient1.id,
            "doctor_id": doctor_user.id,
            "duration": 45,
            "service_type": "Individual Therapy",
            "assessment": "Follow-up session. Patient reports improvement in managing anxiety.",
            "diagnosis": "Generalized Anxiety Disorder (F41.1)",
            "treatment_plan": "Reinforce CBT techniques. Discussed strategies for handling workplace stressors.",
            "session_date": datetime.utcnow(),
            "cpt_code": "90834",
        }
        session3 = session_service.create_session(clinic_id, session3_data)
        logger.info(
            f"Created session for patient {patient1.id} on {session3.session_date}"
        )

        # Add sessions for the new patients
        session4_data = {
            "patient_id": patient3.id,
            "doctor_id": doctor_user.id,
            "duration": 50,
            "service_type": "Individual Therapy",
            "assessment": "Patient struggling with work-life balance and stress management.",
            "diagnosis": "Adjustment Disorder with Mixed Anxiety and Depressed Mood (F43.23)",
            "treatment_plan": "Focus on stress reduction techniques and coping strategies for workplace challenges.",
            "session_date": datetime.utcnow() - timedelta(days=14),
            "cpt_code": "90834",
        }
        session4 = session_service.create_session(clinic_id, session4_data)
        logger.info(
            f"Created session for patient {patient3.id} on {session4.session_date}"
        )

        session5_data = {
            "patient_id": patient4.id,
            "doctor_id": doctor_user.id,
            "duration": 45,
            "service_type": "Individual Therapy",
            "assessment": "Young adult presenting with academic stress and social anxiety.",
            "diagnosis": "Social Anxiety Disorder (F40.10)",
            "treatment_plan": "CBT approach focusing on exposure therapy and social skills development.",
            "session_date": datetime.utcnow() - timedelta(days=3),
            "cpt_code": "90834",
        }
        session5 = session_service.create_session(clinic_id, session5_data)
        logger.info(
            f"Created session for patient {patient4.id} on {session5.session_date}"
        )

        # 4. Populate medical codes
        medical_code_repo = MedicalCodeRepository(db)
        medical_code_repo.populate_initial_codes(clinic_id)
        logger.info("Populated initial medical codes.")

        logger.info("✅ Initial data populated successfully!")

        # 5. Add additional sample data for specific clinics
        add_riverside_wellness_sample_data(clinic_id)

    except Exception as e:
        logger.error(f"❌ Error populating initial data: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Initialize the Pxyc Database for a specific clinic."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Drop all tables and re-initialize the database.",
    )
    parser.add_argument(
        "--clinic",
        type=str,
        default="default_clinic",
        help="Clinic ID to initialize (default: default_clinic). Use 'all' to initialize all configured clinics.",
    )
    args = parser.parse_args()

    # Get list of clinics to initialize
    if args.clinic == "all":
        clinic_config = get_clinic_config()
        clinics = clinic_config.get_all_clinics()
        logger.info(f"🚀 Initializing databases for all clinics: {', '.join(clinics)}")
    else:
        clinics = [args.clinic]
        logger.info(f"🚀 Initializing database for clinic: {args.clinic}")

    # Initialize each clinic database
    for clinic_id in clinics:
        logger.info(f"\n{'='*60}")
        logger.info(f"Processing clinic: {clinic_id}")
        logger.info(f"{'='*60}")

        try:
            if args.force:
                logger.warning(
                    f"🚨 --force flag detected. Dropping all tables for {clinic_id}."
                )
                drop_db_tables(clinic_id)

            create_db_tables(clinic_id)
            init_db(clinic_id)
            logger.info(f"✅ Database initialization complete for {clinic_id}!")
        except Exception as e:
            logger.error(f"❌ Failed to initialize {clinic_id}: {e}")
            if len(clinics) == 1:
                # If only one clinic, propagate the error
                raise
            # Otherwise, continue with other clinics
            continue

    logger.info(f"\n{'='*60}")
    logger.info("✅ All database initialization tasks complete!")
    logger.info(f"{'='*60}")
