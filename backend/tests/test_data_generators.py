"""
Test Data Generators and Mock Stores

This module provides centralized synthetic test data generation for all tests.
ALL DATA IS SYNTHETIC - No real patient information, real GCP credentials, or production data.

Purpose:
- Centralized test data management
- Consistent synthetic data across all tests
- Reuses data from init_db.py and reference code files (SINGLE SOURCE OF TRUTH)
- Easy to maintain and update test datasets
- Complete isolation from real systems

Usage:
    from tests.test_data_generators import SyntheticDataStore

    # Get synthetic patient
    patient = SyntheticDataStore.get_synthetic_patient()

    # Get synthetic clinical note
    note = SyntheticDataStore.get_synthetic_clinical_note()
"""

from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import random
import sys
import os

# Add backend directory to path to import reference data
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

# Import reference codes from single source of truth
from data.reference_codes.seed_cpt_codes import CPT_CODES
from data.reference_codes.seed_icd10_codes import ICD10_CODES
from data.reference_codes.seed_pos_codes import POS_CODES


class SyntheticDataStore:
    """
    Centralized store for all synthetic test data.
    This class provides factory methods for generating consistent test data.
    REUSES DATA FROM init_db.py and reference code files - SINGLE SOURCE OF TRUTH
    """

    # ============================================================================
    # Medical Codes and Reference Data (from seed files)
    # ============================================================================

    # Build CPT codes dict from actual seed data
    _CPT_DICT = {
        code["code"]: {
            "description": code["description"],
            "duration": (
                (code["max_duration_minutes"] + code["min_duration_minutes"]) // 2
                if code.get("max_duration_minutes")
                else 60
            ),
        }
        for code in CPT_CODES
    }

    # Build ICD codes dict from actual seed data
    _ICD_DICT = {code["code"]: code["description"] for code in ICD10_CODES}

    # Build POS codes dict from actual seed data
    _POS_DICT = {code["pos_code"]: code["description"] for code in POS_CODES}

    MEDICAL_CODES = {
        "cpt_codes": _CPT_DICT,
        "icd_codes": _ICD_DICT,
        "dsm_codes": _ICD_DICT,  # Reuse ICD codes for DSM mapping in tests
        "modifiers": {
            "95": "Synchronous telemedicine service",
            "GT": "Via interactive audio and video telecommunications",
            "HK": "Specialized mental health program",
            "HA": "Child/adolescent program",
            "HO": "Mental health service",
            "UC": "Medicaid level of care",
        },
        "place_of_service": _POS_DICT,
    }

    # ============================================================================
    # Geographic and Organizational Data (reuse from init_db.py)
    # ============================================================================

    # Payer names from init_db.py populate_payer_configurations()
    _PAYER_NAMES = [
        "Blue Cross Blue Shield",
        "Medicare",
        "Medicaid",
        "UnitedHealthcare",
        "Aetna",
    ]

    GAZETTEERS = {
        "states": [
            "CA",
            "NY",
            "TX",
            "FL",
            "IL",
            "OH",
            "PA",
            "MI",
            "GA",
            "NC",
            "AZ",
            "ND",
            "UT",
            "KY",
        ],
        "cities": [
            "Anytown",
            "Otherville",
            "Springfield",
            "Riverside",
            "Atlanta",
            "Orlando",
            "Phoenix",
        ],
        "payers": _PAYER_NAMES,
        "clinic_names": [
            "Pine Valley Mental Health Clinic",
            "Oakwood Behavioral Health Center",
            "Riverside Wellness Center",
            "Default Mental Health Clinic",
        ],
    }

    # ============================================================================
    # Clinical Documentation Templates (Synthetic)
    # ============================================================================

    CLINICAL_NOTES = {
        'individual_therapy': """
Patient: {patient_name} (ID: {patient_id})
Date: {date}
Session Type: Individual Therapy
Duration: {duration} minutes
Modality: {modality}

Presenting Problem:
Patient presented for individual therapy session. Reports {mood} mood and {anxiety} anxiety levels.

Interventions:
- Cognitive Behavioral Therapy techniques
- Mindfulness exercises
- Coping skills development

Progress:
Patient demonstrated {progress} with therapeutic interventions.

Plan:
Continue with weekly individual therapy sessions.
Next appointment scheduled for {next_date}.

CPT Code: {cpt_code}
Diagnosis: {diagnosis} ({icd_code})
""",
        'crisis_intervention': """
Patient: {patient_name} (ID: {patient_id})
Date: {date}
Session Type: Crisis Intervention
Duration: {duration} minutes

Crisis Situation:
Patient presented in acute distress. {crisis_description}

Safety Assessment:
- Suicidal ideation: {si_status}
- Homicidal ideation: {hi_status}
- Safety plan: {safety_plan}

Interventions:
- Crisis stabilization techniques
- Safety planning
- Resource coordination

Disposition:
{disposition}

CPT Code: 90839
""",
        'group_therapy': """
Group Session: {group_name}
Date: {date}
Duration: {duration} minutes
Participants: {participant_count}

Group Focus: {group_topic}

Summary:
Group members engaged in therapeutic activities focused on {theme}.

CPT Code: 90853
"""
    }

    # ============================================================================
    # Billing Rules (Synthetic - Not Real Payer Requirements)
    # ============================================================================

    BILLING_RULES = {
        'state_telehealth_rules': {
            'CA': {
                'modifier': '95',
                'pos_code': '02',
                'requirements': [
                    'HIPAA-compliant video platform required',
                    'Patient consent must be documented',
                    'Synchronous audio and video required'
                ],
                'source': 'Synthetic CA State Rules (Test Data)'
            },
            'TX': {
                'modifier': '95',
                'pos_code': '02',
                'requirements': [
                    'Secure connection required',
                    'Documentation of telehealth modality',
                    'Patient location must be documented'
                ],
                'source': 'Synthetic TX State Rules (Test Data)'
            },
            'NY': {
                'modifier': 'GT',
                'pos_code': '02',
                'requirements': [
                    'Licensed telehealth platform',
                    'Written consent required',
                    'Real-time interaction documented'
                ],
                'source': 'Synthetic NY State Rules (Test Data)'
            }
        },
        'payer_specific_rules': {
            'Synthetic Insurance Co': {
                'preauth_required': ['90791', '90839'],
                'documentation_requirements': [
                    'Treatment plan required',
                    'Progress notes within 24 hours',
                    'Diagnosis must be documented'
                ],
                'modifiers': {'telehealth': '95'},
                'source': 'Synthetic Payer Manual (Test Data)'
            },
            'Mock Health Plan': {
                'preauth_required': ['90837', '90853'],
                'documentation_requirements': [
                    'Prior authorization for extended sessions',
                    'Medical necessity documentation'
                ],
                'modifiers': {'telehealth': '95', 'crisis': 'UC'},
                'source': 'Mock Payer Guidelines (Test Data)'
            }
        }
    }

    # ============================================================================
    # Patient Data Generators
    # ============================================================================

    @staticmethod
    def get_synthetic_patient(patient_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate a synthetic patient record.
        All data is completely fictional - no real patient information.
        """
        if not patient_id:
            patient_id = f"TEST-{random.randint(1000, 9999)}"

        first_names = ['TestPatient', 'SynthPatient', 'MockPatient', 'DemoPatient']
        last_names = ['Synthetic', 'TestData', 'MockRecord', 'FakeEntry']

        state = random.choice(SyntheticDataStore.GAZETTEERS["states"])
        city = random.choice(SyntheticDataStore.GAZETTEERS["cities"])

        return {
            "id": patient_id,
            "first_name": random.choice(first_names),
            "last_name": random.choice(last_names),
            "date_of_birth": "1990-01-01",
            "gender": random.choice(
                ["M", "F", "O"]
            ),  # Single letter format for Demographics schema
            "phone": "555-0100",  # Valid phone format for testing
            "email": f"test-{patient_id}@synthetic-data.example",
            "address": f"{random.randint(100, 999)} Test Street",
            "city": city,
            "state": state,
            "zip_code": "12345",  # Valid ZIP for testing
            "insurance": {
                "insurance_name": random.choice(
                    SyntheticDataStore.GAZETTEERS["payers"]
                ),
                "policy_number": f"POL-{random.randint(100000, 999999)}",
                "group_number": f"GRP-{random.randint(1000, 9999)}",
                "subscriber_id": f"SUB-{random.randint(100000, 999999)}",
                "relationship_to_subscriber": "self",  # Lowercase for InsuranceInfo schema
                "effective_date": "2024-01-01",
                "expiration_date": "2024-12-31",
            },
            "notes": "SYNTHETIC TEST DATA - Not a real patient",
        }

    @staticmethod
    def get_synthetic_clinical_note(
        note_type: str = 'individual_therapy',
        patient_name: str = 'TestPatient Synthetic',
        patient_id: str = 'TEST-1234'
    ) -> str:
        """
        Generate a synthetic clinical note.
        All content is fictional for testing purposes.
        """
        template = SyntheticDataStore.CLINICAL_NOTES.get(
            note_type,
            SyntheticDataStore.CLINICAL_NOTES['individual_therapy']
        )

        today = datetime.now()
        next_week = today + timedelta(days=7)

        return template.format(
            patient_name=patient_name,
            patient_id=patient_id,
            date=today.strftime('%Y-%m-%d'),
            duration=random.choice([30, 45, 60]),
            modality=random.choice(['In-person', 'Telehealth']),
            mood=random.choice(['stable', 'improved', 'variable']),
            anxiety=random.choice(['low', 'moderate', 'manageable']),
            progress=random.choice(['good progress', 'steady improvement', 'active engagement']),
            next_date=next_week.strftime('%Y-%m-%d'),
            cpt_code='90834',
            diagnosis='Major Depressive Disorder, Single Episode, Moderate',
            icd_code='F32.1',
            crisis_description='Experiencing acute stress',
            si_status='Denied',
            hi_status='Denied',
            safety_plan='Safety plan reviewed and updated',
            disposition='Scheduled for follow-up',
            group_name='Test Group Session',
            participant_count=random.randint(5, 10),
            group_topic='Coping Skills',
            theme='stress management'
        )

    @staticmethod
    def get_synthetic_session_data() -> Dict[str, Any]:
        """
        Generate synthetic session/appointment data.
        """
        return {
            'id': f'SESSION-{random.randint(1000, 9999)}',
            'patient_id': f'TEST-{random.randint(1000, 9999)}',
            'provider_id': f'PROV-{random.randint(100, 999)}',
            'session_type': random.choice(['individual', 'family', 'group', 'crisis']),
            'duration': random.choice([30, 45, 60, 90]),
            'modality': random.choice(['in-person', 'telehealth']),
            'date': datetime.now().strftime('%Y-%m-%d'),
            'time': '10:00 AM',
            'status': random.choice(['scheduled', 'completed', 'cancelled']),
            'notes': 'Synthetic session data for testing'
        }

    @staticmethod
    def get_synthetic_claim_data() -> Dict[str, Any]:
        """
        Generate synthetic claim data for billing tests.
        """
        return {
            'id': f'CLAIM-{random.randint(10000, 99999)}',
            'patient_id': f'TEST-{random.randint(1000, 9999)}',
            'provider_id': f'PROV-{random.randint(100, 999)}',
            'service_date': datetime.now().strftime('%Y-%m-%d'),
            'cpt_code': random.choice(list(SyntheticDataStore.MEDICAL_CODES['cpt_codes'].keys())),
            'icd_code': random.choice(list(SyntheticDataStore.MEDICAL_CODES['icd_codes'].keys())),
            'modifiers': [random.choice(list(SyntheticDataStore.MEDICAL_CODES['modifiers'].keys()))],
            'place_of_service': random.choice(list(SyntheticDataStore.MEDICAL_CODES['place_of_service'].keys())),
            'charge_amount': round(random.uniform(100.0, 300.0), 2),
            'status': 'pending',
            'notes': 'Synthetic claim for testing'
        }

    # ============================================================================
    # Mock AI/GCP Response Generators
    # ============================================================================

    @staticmethod
    def get_mock_ai_code_extraction_response() -> Dict[str, List[str]]:
        """
        Generate mock AI response for code extraction.
        Simulates what Vertex AI would return without making real API calls.
        """
        return {
            'cpt_codes': [random.choice(list(SyntheticDataStore.MEDICAL_CODES['cpt_codes'].keys()))],
            'icd_codes': [random.choice(list(SyntheticDataStore.MEDICAL_CODES['icd_codes'].keys()))],
            'dsm_codes': [random.choice(list(SyntheticDataStore.MEDICAL_CODES['dsm_codes'].keys()))],
            'modifiers': [random.choice(list(SyntheticDataStore.MEDICAL_CODES['modifiers'].keys()))],
            'confidence': 0.95,
            'processing_time_ms': random.randint(100, 500)
        }

    @staticmethod
    def get_mock_ai_billing_rule_response(rule_type: str = 'state') -> Dict[str, Any]:
        """
        Generate mock AI response for billing rule generation.
        Simulates Vertex AI response without real API calls.
        """
        if rule_type == 'state':
            state = random.choice(list(SyntheticDataStore.BILLING_RULES['state_telehealth_rules'].keys()))
            return SyntheticDataStore.BILLING_RULES['state_telehealth_rules'][state]
        else:
            payer = random.choice(list(SyntheticDataStore.BILLING_RULES['payer_specific_rules'].keys()))
            return SyntheticDataStore.BILLING_RULES['payer_specific_rules'][payer]

    @staticmethod
    def get_mock_vertex_ai_client():
        """
        Create a fully mocked Vertex AI client.
        Returns a mock object that simulates Vertex AI without any real connection.
        """
        from unittest.mock import Mock

        mock_client = Mock()
        mock_client.generate_content = Mock(
            return_value=Mock(text="Synthetic AI response for testing")
        )
        mock_client.model_name = 'test-model'
        mock_client.project_id = 'test-synthetic-project'
        mock_client.location = 'test-region'

        return mock_client

    # ============================================================================
    # Bulk Data Generators
    # ============================================================================

    @staticmethod
    def generate_patient_cohort(count: int = 10) -> List[Dict[str, Any]]:
        """
        Generate a cohort of synthetic patients for testing.
        """
        return [
            SyntheticDataStore.get_synthetic_patient(f'TEST-{1000 + i}')
            for i in range(count)
        ]

    @staticmethod
    def generate_session_batch(count: int = 20) -> List[Dict[str, Any]]:
        """
        Generate a batch of synthetic sessions for testing.
        """
        return [
            SyntheticDataStore.get_synthetic_session_data()
            for _ in range(count)
        ]

    @staticmethod
    def generate_claim_batch(count: int = 50) -> List[Dict[str, Any]]:
        """
        Generate a batch of synthetic claims for testing.
        """
        return [
            SyntheticDataStore.get_synthetic_claim_data()
            for _ in range(count)
        ]


# ============================================================================
# Convenience Functions
# ============================================================================

def get_all_synthetic_cpt_codes() -> List[str]:
    """Get list of all synthetic CPT codes."""
    return list(SyntheticDataStore.MEDICAL_CODES['cpt_codes'].keys())


def get_all_synthetic_icd_codes() -> List[str]:
    """Get list of all synthetic ICD codes."""
    return list(SyntheticDataStore.MEDICAL_CODES['icd_codes'].keys())


def get_synthetic_state_rules(state: str) -> Dict[str, Any]:
    """Get synthetic billing rules for a specific state."""
    return SyntheticDataStore.BILLING_RULES['state_telehealth_rules'].get(
        state,
        SyntheticDataStore.BILLING_RULES['state_telehealth_rules']['CA']  # Default
    )


def get_synthetic_payer_rules(payer: str) -> Dict[str, Any]:
    """Get synthetic billing rules for a specific payer."""
    return SyntheticDataStore.BILLING_RULES['payer_specific_rules'].get(
        payer,
        list(SyntheticDataStore.BILLING_RULES['payer_specific_rules'].values())[0]  # Default
    )
