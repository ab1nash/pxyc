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
from app.core.data_core.data_schema import Demographics, InsuranceInfo, InsuranceType

# Claims module imports
from app.models.payer_config import PayerConfiguration, PayerRuleSet
from app.models.reference_codes import (
    MedicalServiceCode,
    DiagnosisCode,
    PlaceOfServiceCode,
    ProviderTaxonomyCode,
)
from data.reference_codes.seed_cpt_codes import CPT_CODES
from data.reference_codes.seed_icd10_codes import ICD10_CODES
from data.reference_codes.seed_pos_codes import POS_CODES
from data.reference_codes.seed_taxonomy_codes import TAXONOMY_CODES

# FHIR/DaVinci models
from app.models.payer import Payer
from app.models.visit_type import VisitType
from app.models.organization import Organization
from app.models.provider import Provider

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def populate_payer_configurations(clinic_id: str):
    """
    Populate payer configurations with common insurance payers

    Args:
        clinic_id: The clinic identifier
    """
    logger.info("Populating payer configurations...")

    payers_data = [
        {
            "payer_name": "Blue Cross Blue Shield",
            "payer_type": "Commercial",
            "address": "PO Box 9001",
            "city": "Chicago",
            "state": "IL",
            "zip_code": "60680",
            "phone": "1-800-262-2583",
            "is_active": True,
        },
        {
            "payer_name": "Medicare",
            "payer_type": "Medicare",
            "address": "PO Box 6800",
            "city": "Fargo",
            "state": "ND",
            "zip_code": "58108",
            "phone": "1-800-633-4227",
            "is_active": True,
        },
        {
            "payer_name": "Medicaid",
            "payer_type": "Medicaid",
            "address": "State Medicaid Office",
            "city": "Sacramento",
            "state": "CA",
            "zip_code": "95814",
            "phone": "1-800-541-5555",
            "is_active": True,
        },
        {
            "payer_name": "UnitedHealthcare",
            "payer_type": "Commercial",
            "address": "PO Box 30555",
            "city": "Salt Lake City",
            "state": "UT",
            "zip_code": "84130",
            "phone": "1-800-328-5979",
            "is_active": True,
        },
        {
            "payer_name": "Aetna",
            "payer_type": "Commercial",
            "address": "PO Box 14079",
            "city": "Lexington",
            "state": "KY",
            "zip_code": "40512",
            "phone": "1-800-872-3862",
            "is_active": True,
        },
    ]

    payers_created = []
    for payer_data in payers_data:
        payer = PayerConfiguration(clinic_id=clinic_id, **payer_data)
        payers_created.append(payer)

    logger.info(f"Created {len(payers_created)} payer configurations")
    return payers_created


def populate_payer_rules(clinic_id: str, payers: list):
    """
    Populate payer-specific billing rules

    Args:
        clinic_id: The clinic identifier
        payers: List of payer configurations
    """
    logger.info("Populating payer rules...")

    # Find Medicare payer
    medicare_payer = next((p for p in payers if p.payer_type == "Medicare"), None)

    rules_data = []

    if medicare_payer:
        # Medicare audio-only telehealth modifier
        rules_data.append(
            {
                "payer_id": medicare_payer.id,
                "rule_type": "REQUIRED_MODIFIER",
                "condition_json": {
                    "modality": ["Telehealth (Audio-Only)", "Audio Only"],
                    "service_codes": ["90832", "90834", "90837"],
                },
                "action_json": {"apply_modifier": "93"},
                "priority": 10,
                "effective_date_start": "2023-01-01",
                "is_active": True,
            }
        )

    # Global telehealth modifier rule
    rules_data.append(
        {
            "payer_id": None,  # Global rule
            "rule_type": "TELEHEALTH_MODIFIER",
            "condition_json": {
                "modality": ["Telehealth (Audio/Video)", "Video"],
                "pos_codes": ["10", "02"],
            },
            "action_json": {"apply_modifier": "95"},
            "priority": 5,
            "is_active": True,
        }
    )

    rules_created = []
    for rule_data in rules_data:
        rule = PayerRuleSet(clinic_id=clinic_id, **rule_data)
        rules_created.append(rule)

    logger.info(f"Created {len(rules_created)} payer rules")
    return rules_created


def populate_reference_codes(clinic_id: str):
    """
    Populate reference code tables with CPT, ICD-10, POS, and taxonomy codes

    Args:
        clinic_id: The clinic identifier
    """
    logger.info("Populating reference codes...")

    # CPT Codes
    logger.info(f"Adding {len(CPT_CODES)} CPT codes...")
    cpt_codes = []
    for cpt_data in CPT_CODES:
        cpt = MedicalServiceCode(clinic_id=clinic_id, **cpt_data)
        cpt_codes.append(cpt)

    # ICD-10 Codes
    logger.info(f"Adding {len(ICD10_CODES)} ICD-10 codes...")
    icd_codes = []
    for icd_data in ICD10_CODES:
        icd = DiagnosisCode(clinic_id=clinic_id, **icd_data)
        icd_codes.append(icd)

    # POS Codes
    logger.info(f"Adding {len(POS_CODES)} Place of Service codes...")
    pos_codes = []
    for pos_data in POS_CODES:
        pos = PlaceOfServiceCode(clinic_id=clinic_id, **pos_data)
        pos_codes.append(pos)

    # Taxonomy Codes
    logger.info(f"Adding {len(TAXONOMY_CODES)} provider taxonomy codes...")
    taxonomy_codes = []
    for taxonomy_data in TAXONOMY_CODES:
        taxonomy = ProviderTaxonomyCode(clinic_id=clinic_id, **taxonomy_data)
        taxonomy_codes.append(taxonomy)

    logger.info(
        f"Created {len(cpt_codes)} CPT, {len(icd_codes)} ICD-10, {len(pos_codes)} POS, {len(taxonomy_codes)} taxonomy codes"
    )

    return {
        "cpt": cpt_codes,
        "icd": icd_codes,
        "pos": pos_codes,
        "taxonomy": taxonomy_codes,
    }


def populate_fhir_payers():
    """
    Populate FHIR payer configurations for Da Vinci testing

    Returns:
        List of created Payer objects
    """
    logger.info("Populating FHIR payers...")

    payers_data = [
        {
            "id": "davinci_local",
            "name": "Da Vinci Test-EHR (Local)",
            "payer_identifier": "davinci_ri",
            "payer_fhir_endpoint_pas": "http://localhost:8080/test-ehr/r4",
            "payer_fhir_endpoint_crd": "http://localhost:8080/test-ehr/r4",
            "payer_fhir_endpoint_dtr": "http://localhost:8080/test-ehr/r4",
            "payer_auth_server_endpoint": None,
            "supported_workflows": ["PAS", "CRD", "DTR"],
            "requires_pre_auth_codes": ["90834", "90837"],
            "is_active": True,
        },
        {
            "id": "hapi_test",
            "name": "HAPI FHIR Public Test Server",
            "payer_identifier": "hapi_test",
            "payer_fhir_endpoint_pas": "http://hapi.fhir.org/baseR4",
            "payer_fhir_endpoint_crd": None,
            "payer_fhir_endpoint_dtr": None,
            "payer_auth_server_endpoint": None,
            "supported_workflows": ["PAS"],
            "requires_pre_auth_codes": ["90834", "90837"],
            "is_active": True,
        },
    ]

    payers_created = []
    for payer_data in payers_data:
        payer = Payer(**payer_data)
        payers_created.append(payer)

    logger.info(f"Created {len(payers_created)} FHIR payer configurations")
    return payers_created


def populate_visit_types():
    """
    Populate standard visit types with CPT code mappings

    Returns:
        List of created VisitType objects
    """
    logger.info("Populating visit types...")

    visit_types_data = [
        {
            "id": "psychotherapy_30",
            "name": "Psychotherapy, 30 minutes",
            "cpt_code": "90832",
            "description": "Individual psychotherapy, 30 minutes",
            "duration_minutes": 30,
            "requires_pre_auth": True,
            "is_active": True,
        },
        {
            "id": "psychotherapy_45",
            "name": "Psychotherapy, 45 minutes",
            "cpt_code": "90834",
            "description": "Individual psychotherapy, 45 minutes",
            "duration_minutes": 45,
            "requires_pre_auth": True,
            "is_active": True,
        },
        {
            "id": "psychotherapy_60",
            "name": "Psychotherapy, 60 minutes",
            "cpt_code": "90837",
            "description": "Individual psychotherapy, 60 minutes",
            "duration_minutes": 60,
            "requires_pre_auth": True,
            "is_active": True,
        },
        {
            "id": "initial_evaluation",
            "name": "Psychiatric Diagnostic Evaluation",
            "cpt_code": "90791",
            "description": "Initial diagnostic psychiatric evaluation",
            "duration_minutes": 60,
            "requires_pre_auth": False,
            "is_active": True,
        },
        {
            "id": "family_therapy",
            "name": "Family Psychotherapy",
            "cpt_code": "90847",
            "description": "Family psychotherapy with patient present, 50 minutes",
            "duration_minutes": 50,
            "requires_pre_auth": True,
            "is_active": True,
        },
        {
            "id": "group_therapy",
            "name": "Group Psychotherapy",
            "cpt_code": "90853",
            "description": "Group psychotherapy",
            "duration_minutes": 60,
            "requires_pre_auth": False,
            "is_active": True,
        },
    ]

    visit_types_created = []
    for vt_data in visit_types_data:
        visit_type = VisitType(**vt_data)
        visit_types_created.append(visit_type)

    logger.info(f"Created {len(visit_types_created)} visit types")
    return visit_types_created


def populate_organizations(clinic_id: str):
    """
    Populate default organization for the clinic

    Args:
        clinic_id: The clinic identifier

    Returns:
        List of created Organization objects
    """
    logger.info(f"Populating organizations for {clinic_id}...")

    # Create default clinic organization based on clinic_id
    org_configs = {
        "pine_valley_clinic": {
            "id": "org_pine_valley",
            "name": "Pine Valley Mental Health Clinic",
            "npi": "1234567890",
            "tax_id": "12-3456789",
            "address_street": "123 Pine Street",
            "address_city": "Pine Valley",
            "address_state": "CA",
            "address_zip": "90210",
            "phone": "(555) 123-4567",
            "email": "contact@pinevalley.com",
            "organization_type": "clinic",
        },
        "oakwood_behavioral": {
            "id": "org_oakwood",
            "name": "Oakwood Behavioral Health Center",
            "npi": "1234567891",
            "tax_id": "12-3456790",
            "address_street": "456 Oak Avenue",
            "address_city": "Oakwood",
            "address_state": "NY",
            "address_zip": "10001",
            "phone": "(555) 234-5678",
            "email": "contact@oakwood.com",
            "organization_type": "clinic",
        },
        "riverside_wellness": {
            "id": "org_riverside",
            "name": "Riverside Wellness Center",
            "npi": "1234567892",
            "tax_id": "12-3456791",
            "address_street": "789 River Road",
            "address_city": "Riverside",
            "address_state": "TX",
            "address_zip": "75001",
            "phone": "(555) 345-6789",
            "email": "contact@riverside.com",
            "organization_type": "clinic",
        },
        "default_clinic": {
            "id": "org_default",
            "name": "Default Mental Health Clinic",
            "npi": "1234567893",
            "tax_id": "12-3456792",
            "address_street": "100 Main Street",
            "address_city": "Anytown",
            "address_state": "CA",
            "address_zip": "90001",
            "phone": "(555) 000-0000",
            "email": "contact@defaultclinic.com",
            "organization_type": "clinic",
        },
    }

    org_config = org_configs.get(clinic_id, org_configs["default_clinic"])
    org_config["clinic_id"] = clinic_id
    org_config["is_active"] = True

    organization = Organization(**org_config)

    logger.info(f"Created organization: {organization.name}")
    return [organization]


def populate_providers(clinic_id: str, doctor_user):
    """
    Populate default provider linked to the doctor user

    Args:
        clinic_id: The clinic identifier
        doctor_user: The doctor User object to link to

    Returns:
        List of created Provider objects
    """
    logger.info(f"Populating providers for {clinic_id}...")

    provider_data = {
        "id": f"prov_{doctor_user.id}",
        "clinic_id": clinic_id,
        "user_id": doctor_user.id,
        "first_name": "Evelyn",
        "last_name": "Taylor",
        "middle_name": "Marie",
        "npi": "9876543210",
        "taxonomy_code": "1041C0700X",  # Clinical Psychologist
        "specialization": "Clinical Psychology",
        "license_number": "PSY12345",
        "license_state": "CA",
        "is_active": True,
    }

    provider = Provider(**provider_data)

    logger.info(f"Created provider: Dr. {provider.get_full_name()}")
    return [provider]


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
            insurance_type=InsuranceType.GROUP_HEALTH_PLAN,
            subscriber_id="S123456789",
            relationship_to_subscriber="self",
            effective_date="2023-01-01",
            insured_name="SAME",
            insured_dob="1985-03-15",
            insured_sex="M",
            insured_address="SAME",
            payer_id="bcbs_001",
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
            policy_number="MCD987654321",
            group_number=None,
            insurance_name="Medicaid",
            insurance_type=InsuranceType.MEDICAID,
            subscriber_id="S987654321",
            relationship_to_subscriber="self",
            effective_date="2022-01-01",
            insured_name="SAME",
            insured_dob="1978-11-22",
            insured_sex="F",
            insured_address="SAME",
            payer_id="medicaid_001",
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
            policy_number="TRI555666777",
            group_number="MIL24680",
            insurance_name="TRICARE",
            insurance_type=InsuranceType.TRICARE,
            subscriber_id="S555666777",
            relationship_to_subscriber="self",
            effective_date="2023-01-01",
            insured_name="SAME",
            insured_dob="1992-07-08",
            insured_sex="F",
            insured_address="SAME",
            payer_id="tricare_001",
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
            policy_number="CHV888999000",
            group_number=None,
            insurance_name="CHAMPVA",
            insurance_type=InsuranceType.CHAMPVA,
            subscriber_id="S888999000",
            relationship_to_subscriber="self",
            effective_date="2024-01-01",
            insured_name="SAME",
            insured_dob="2001-04-12",
            insured_sex="M",
            insured_address="SAME",
            payer_id="champva_001",
        )
        patient4_data = {
            **demographics4.dict(),
            **insurance4.dict(),
            "created_by": admin_user.id,
        }
        patient4 = patient_service.create_patient(clinic_id, patient4_data)
        logger.info(f"Created patient: {patient4.first_name} {patient4.last_name}")

        # Create patient with dual insurance
        demographics5 = Demographics(
            first_name="Maria",
            last_name="Garcia",
            date_of_birth="1988-09-20",
            gender="F",
            phone="(555) 123-4567",
            address="789 Oak Avenue",
            city="Atlanta",
            state="GA",
            zip_code="30301",
            email="maria.garcia@email.com",
        )
        insurance5 = InsuranceInfo(
            policy_number="MED123456",
            group_number=None,
            insurance_name="Medicare",
            insurance_type=InsuranceType.MEDICARE,
            subscriber_id="1H23456789",
            relationship_to_subscriber="self",
            effective_date="2023-01-01",
            insured_name="SAME",
            insured_dob="1988-09-20",
            insured_sex="F",
            insured_address="SAME",
            payer_id="medicare_001",
        )
        patient5_data = {
            **demographics5.dict(),
            **insurance5.dict(),
            "created_by": admin_user.id,
            # Secondary insurance information
            "secondary_insurance_name": "Blue Cross Blue Shield",
            "secondary_insurance_type": InsuranceType.GROUP_HEALTH_PLAN,
            "secondary_policy_number": "SEC987654",
            "secondary_group_number": "G12345",
            "secondary_subscriber_id": "S987654321",
            "secondary_relationship_to_subscriber": "self",
            "secondary_effective_date": "2023-01-01",
            "secondary_insured_name": "SAME",
            "secondary_insured_dob": "1988-09-20",
            "secondary_insured_sex": "F",
            "secondary_insured_address": "SAME",
            "secondary_payer_id": "bcbs_secondary",
        }
        patient5 = patient_service.create_patient(clinic_id, patient5_data)
        logger.info(
            f"Created patient with dual insurance: {patient5.first_name} {patient5.last_name}"
        )

        # Create dependent patient
        demographics6 = Demographics(
            first_name="Emily",
            last_name="Thompson",
            date_of_birth="2010-04-15",
            gender="F",
            phone="(555) 987-6543",
            address="456 Pine Street",
            city="Orlando",
            state="FL",
            zip_code="32801",
            email="thompson.family@email.com",
        )
        insurance6 = InsuranceInfo(
            policy_number="DEP456789",
            group_number="G99999",
            insurance_name="Aetna",
            insurance_type=InsuranceType.GROUP_HEALTH_PLAN,
            subscriber_id="S456789123",
            relationship_to_subscriber="child",
            effective_date="2023-01-01",
            insured_name="Robert Thompson",
            insured_dob="1980-06-10",
            insured_sex="M",
            insured_address="456 Pine Street, Orlando, FL 32801",
            payer_id="aetna_001",
        )
        patient6_data = {
            **demographics6.dict(),
            **insurance6.dict(),
            "created_by": admin_user.id,
        }
        patient6 = patient_service.create_patient(clinic_id, patient6_data)
        logger.info(
            f"Created dependent patient: {patient6.first_name} {patient6.last_name}"
        )

        # Create patient with more than two insurance plans
        demographics7 = Demographics(
            first_name="Robert",
            last_name="Martinez",
            date_of_birth="1965-12-10",
            gender="M",
            phone="(555) 234-5678",
            address="321 Maple Drive",
            city="Phoenix",
            state="AZ",
            zip_code="85001",
            email="robert.martinez@email.com",
        )
        insurance7 = InsuranceInfo(
            policy_number="MCR789012345",
            group_number=None,
            insurance_name="Medicare",
            insurance_type=InsuranceType.MEDICARE,
            subscriber_id="1H789012345",
            relationship_to_subscriber="self",
            effective_date="2023-01-01",
            insured_name="SAME",
            insured_dob="1965-12-10",
            insured_sex="M",
            insured_address="SAME",
            payer_id="medicare_001",
        )
        patient7_data = {
            **demographics7.dict(),
            **insurance7.dict(),
            "created_by": admin_user.id,
            # Secondary insurance
            "secondary_insurance_name": "AARP Medicare Supplement",
            "secondary_insurance_type": InsuranceType.OTHER,
            "secondary_policy_number": "AARP456789",
            "secondary_group_number": "SUPP123",
            "secondary_subscriber_id": "S456789AAA",
            "secondary_relationship_to_subscriber": "self",
            "secondary_effective_date": "2023-01-01",
            "secondary_insured_name": "SAME",
            "secondary_insured_dob": "1965-12-10",
            "secondary_insured_sex": "M",
            "secondary_insured_address": "SAME",
            "secondary_payer_id": "aarp_supp",
            # Note about tertiary insurance since schema only supports two
            "notes": "TERTIARY INSURANCE: Vision Service Plan (VSP) - Policy# VSP789123, Group# EYE456, Effective: 2023-01-01. Patient also has dental insurance through Delta Dental - Policy# DD321654, Group# DENT789, Effective: 2023-01-01. These additional coverages may be relevant for comprehensive care coordination.",
        }
        patient7 = patient_service.create_patient(clinic_id, patient7_data)
        logger.info(
            f"Created patient with multiple insurance plans: {patient7.first_name} {patient7.last_name}"
        )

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
                "payer_name": "Medicaid",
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
                "payer_name": "TRICARE",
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
                "payer_name": "CHAMPVA",
                "is_active": True,
            },
        )

        # Patient 5 (Maria Garcia) - Active pre-auth with dual insurance
        patient_service.add_pre_authorization(
            patient5.id,
            clinic_id,
            {
                "auth_number": "AUTH005-2024",
                "service_type": "Individual Therapy",
                "approved_sessions": 20,
                "used_sessions": 4,
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "payer_name": "Medicare",
                "is_active": True,
            },
        )

        # Patient 6 (Emily Thompson) - Active pre-auth as dependent
        patient_service.add_pre_authorization(
            patient6.id,
            clinic_id,
            {
                "auth_number": "AUTH006-2024",
                "service_type": "Family Therapy",
                "approved_sessions": 16,
                "used_sessions": 2,
                "start_date": "2024-03-01",
                "end_date": "2025-02-28",
                "payer_name": "Aetna",
                "is_active": True,
            },
        )

        # Patient 7 (Robert Martinez) - Active pre-auth with multiple insurance
        patient_service.add_pre_authorization(
            patient7.id,
            clinic_id,
            {
                "auth_number": "AUTH007-2024",
                "service_type": "Individual Therapy",
                "approved_sessions": 24,
                "used_sessions": 5,
                "start_date": "2024-01-01",
                "end_date": "2024-12-31",
                "payer_name": "Medicare",
                "is_active": True,
                "notes": "Coordination of benefits with multiple insurance plans required",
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

        # Sessions for Patient 5 (Maria Garcia) - Dual insurance
        session6_data = {
            "patient_id": patient5.id,
            "doctor_id": doctor_user.id,
            "duration": 45,
            "service_type": "Individual Therapy",
            "assessment": "Patient with Medicare/BCBS dual coverage. Managing chronic depression with good progress.",
            "diagnosis": "Major Depressive Disorder, single episode, moderate (F32.1)",
            "treatment_plan": "Weekly therapy sessions with medication management coordination. Monitor insurance coordination of benefits.",
            "session_date": datetime.utcnow() - timedelta(days=10),
            "cpt_code": "90834",
        }
        session6 = session_service.create_session(clinic_id, session6_data)
        logger.info(
            f"Created session for patient {patient5.id} on {session6.session_date}"
        )

        # Sessions for Patient 6 (Emily Thompson) - Dependent child
        session7_data = {
            "patient_id": patient6.id,
            "doctor_id": doctor_user.id,
            "duration": 45,
            "service_type": "Family Therapy",
            "assessment": "Adolescent patient presenting with family conflict and school-related anxiety. Parent coverage through Aetna.",
            "diagnosis": "Adjustment Disorder with Anxiety (F43.22)",
            "treatment_plan": "Family therapy sessions with focus on communication skills and coping strategies. Include parent in treatment planning.",
            "session_date": datetime.utcnow() - timedelta(days=8),
            "cpt_code": "90847",
        }
        session7 = session_service.create_session(clinic_id, session7_data)
        logger.info(
            f"Created session for patient {patient6.id} on {session7.session_date}"
        )

        # Multiple sessions for Patient 7 (Robert Martinez) - Test multi-session claim generation
        # Using different CPT codes to test multi-service line handling
        session8_data = {
            "patient_id": patient7.id,
            "doctor_id": doctor_user.id,
            "duration": 45,
            "service_type": "Individual Therapy",
            "assessment": "Patient with multiple insurance coverage (Medicare + AARP + Vision + Dental). Session 1 of 3 for coordinated billing. Initial assessment and treatment planning.",
            "diagnosis": "Post-Traumatic Stress Disorder (F43.10)",
            "treatment_plan": "Begin trauma-focused CBT. Establish therapeutic rapport and assess trauma history. Coordinate benefits across multiple payers.",
            "session_date": datetime.utcnow() - timedelta(days=21),
            "cpt_code": "90834",  # 45-minute psychotherapy
        }
        session8 = session_service.create_session(clinic_id, session8_data)
        logger.info(
            f"Created session 1/3 for patient {patient7.id} on {session8.session_date} (CPT: 90834)"
        )

        session9_data = {
            "patient_id": patient7.id,
            "doctor_id": doctor_user.id,
            "duration": 60,
            "service_type": "Individual Therapy",
            "assessment": "Extended session for deep trauma processing. Patient showing improvement in coping mechanisms. Session 2 of 3.",
            "diagnosis": "Post-Traumatic Stress Disorder (F43.10)",
            "treatment_plan": "Continue trauma-focused CBT with extended processing time. Monitor progress on exposure therapy homework.",
            "session_date": datetime.utcnow() - timedelta(days=14),
            "cpt_code": "90837",  # 60-minute psychotherapy
        }
        session9 = session_service.create_session(clinic_id, session9_data)
        logger.info(
            f"Created session 2/3 for patient {patient7.id} on {session9.session_date} (CPT: 90837)"
        )

        session10_data = {
            "patient_id": patient7.id,
            "doctor_id": doctor_user.id,
            "duration": 30,
            "service_type": "Individual Therapy",
            "assessment": "Brief progress review and check-in session. Patient demonstrating improved emotional regulation. Session 3 of 3 - ready for multi-session claim.",
            "diagnosis": "Post-Traumatic Stress Disorder (F43.10)",
            "treatment_plan": "Transition to bi-weekly sessions. Reinforce grounding techniques and coping strategies.",
            "session_date": datetime.utcnow() - timedelta(days=7),
            "cpt_code": "90832",  # 30-minute psychotherapy
        }
        session10 = session_service.create_session(clinic_id, session10_data)
        logger.info(
            f"Created session 3/3 for patient {patient7.id} on {session10.session_date} (CPT: 90832)"
        )

        logger.info(
            f"✅ Created {10} sessions total, including 3-session sequence with distinct CPT codes (90834, 90837, 90832) for multi-session claim testing"
        )

        # 4. Populate medical codes
        medical_code_repo = MedicalCodeRepository(db)
        medical_code_repo.populate_initial_codes(clinic_id)
        logger.info("Populated initial medical codes.")

        # 5. Populate payer configurations and rules
        # Note: These are Pydantic models for the Claims module canonical data model
        # In production, they would be stored in a config management system or separate tables
        try:
            payers = populate_payer_configurations(clinic_id)
            rules = populate_payer_rules(clinic_id, payers)
            logger.info(
                f"✅ Prepared {len(payers)} payer configurations and {len(rules)} rules"
            )
            logger.info(
                "   (Note: Payers are Pydantic models - would be stored in config/JSON storage in production)"
            )
        except Exception as e:
            logger.warning(f"⚠️  Warning: Could not prepare payer data: {e}")

        # 6. Populate reference codes (CPT, ICD-10, POS, Taxonomy)
        # Note: These are Pydantic models for the Claims module
        # In production, they would be loaded from reference data files or external APIs
        try:
            ref_codes = populate_reference_codes(clinic_id)
            total_codes = sum(len(codes) for codes in ref_codes.values())
            logger.info(f"✅ Prepared {total_codes} reference codes")
            logger.info(
                f"   CPT: {len(ref_codes['cpt'])}, ICD-10: {len(ref_codes['icd'])}, "
                f"POS: {len(ref_codes['pos'])}, Taxonomy: {len(ref_codes['taxonomy'])}"
            )
            logger.info(
                "   (Note: Reference codes are Pydantic models - would be cached/loaded from data files in production)"
            )
        except Exception as e:
            logger.warning(f"⚠️  Warning: Could not prepare reference codes: {e}")

        # 7. Populate FHIR/DaVinci tables (OPTIONAL - for Da Vinci PAS/CRD/DTR workflows)
        logger.info("\n--- Populating FHIR/DaVinci tables (optional) ---")
        try:
            # Payers (not clinic-specific, global)
            try:
                payers = populate_fhir_payers()
                payers_added = 0
                for payer in payers:
                    # Check if payer already exists
                    existing_payer = (
                        db.query(Payer).filter(Payer.id == payer.id).first()
                    )
                    if not existing_payer:
                        db.add(payer)
                        payers_added += 1
                db.commit()
                logger.info(
                    f"✅ Seeded {payers_added} FHIR payers (skipped {len(payers) - payers_added} existing)"
                )
            except Exception as e:
                logger.warning(f"⚠️  Could not seed FHIR payers: {e}")
                db.rollback()

            # Visit types (not clinic-specific, global)
            try:
                visit_types = populate_visit_types()
                vt_added = 0
                for vt in visit_types:
                    # Check if visit type already exists
                    existing_vt = (
                        db.query(VisitType).filter(VisitType.id == vt.id).first()
                    )
                    if not existing_vt:
                        db.add(vt)
                        vt_added += 1
                db.commit()
                logger.info(
                    f"✅ Seeded {vt_added} visit types (skipped {len(visit_types) - vt_added} existing)"
                )
            except Exception as e:
                logger.warning(f"⚠️  Could not seed visit types: {e}")
                db.rollback()

            # Organizations (clinic-specific)
            try:
                organizations = populate_organizations(clinic_id)
                org_added = 0
                for org in organizations:
                    # Check if organization already exists
                    existing_org = (
                        db.query(Organization).filter(Organization.id == org.id).first()
                    )
                    if not existing_org:
                        db.add(org)
                        org_added += 1
                db.commit()
                logger.info(
                    f"✅ Seeded {org_added} organizations for {clinic_id} (skipped {len(organizations) - org_added} existing)"
                )
            except Exception as e:
                logger.warning(f"⚠️  Could not seed organizations: {e}")
                db.rollback()

            # Providers (clinic-specific, linked to doctor user)
            try:
                providers = populate_providers(clinic_id, doctor_user)
                prov_added = 0
                for prov in providers:
                    # Check if provider already exists
                    existing_prov = (
                        db.query(Provider).filter(Provider.id == prov.id).first()
                    )
                    if not existing_prov:
                        db.add(prov)
                        prov_added += 1
                db.commit()
                logger.info(
                    f"✅ Seeded {prov_added} providers for {clinic_id} (skipped {len(providers) - prov_added} existing)"
                )
            except Exception as e:
                logger.warning(f"⚠️  Could not seed providers: {e}")
                db.rollback()

            logger.info("--- FHIR/DaVinci tables seeding complete ---\n")

        except Exception as e:
            logger.warning(
                f"⚠️  Warning: FHIR/DaVinci table seeding encountered errors: {e}"
            )
            logger.info("   Existing functionality will continue to work normally.")

        logger.info("✅ Initial data populated successfully!")

        # 8. Add additional sample data for specific clinics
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
