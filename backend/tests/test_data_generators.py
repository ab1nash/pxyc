"""
Test Data Generators and Mock Stores

This module provides centralized synthetic test data generation for all tests.
ALL DATA IS SYNTHETIC - No real patient information, real GCP credentials, or production data.

Purpose:
- Centralized test data management
- Consistent synthetic data across all tests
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


class SyntheticDataStore:
    """
    Centralized store for all synthetic test data.
    This class provides factory methods for generating consistent test data.
    """
    
    # ============================================================================
    # Medical Codes and Reference Data (Synthetic)
    # ============================================================================
    
    MEDICAL_CODES = {
        'cpt_codes': {
            '90791': {'description': 'Psychiatric diagnostic evaluation', 'duration': 60},
            '90832': {'description': 'Psychotherapy 30 minutes', 'duration': 30},
            '90834': {'description': 'Psychotherapy 45 minutes', 'duration': 45},
            '90837': {'description': 'Psychotherapy 60 minutes', 'duration': 60},
            '90839': {'description': 'Psychotherapy for crisis, first 60 minutes', 'duration': 60},
            '90846': {'description': 'Family psychotherapy without patient', 'duration': 50},
            '90847': {'description': 'Family psychotherapy with patient', 'duration': 50},
            '90853': {'description': 'Group psychotherapy', 'duration': 60},
        },
        'icd_codes': {
            'F32.0': 'Major depressive disorder, single episode, mild',
            'F32.1': 'Major depressive disorder, single episode, moderate',
            'F32.2': 'Major depressive disorder, single episode, severe',
            'F33.0': 'Major depressive disorder, recurrent, mild',
            'F41.0': 'Panic disorder',
            'F41.1': 'Generalized anxiety disorder',
            'F43.10': 'Post-traumatic stress disorder, unspecified',
            'F43.12': 'Post-traumatic stress disorder, chronic',
        },
        'dsm_codes': {
            '296.21': 'Major Depressive Disorder, Single Episode, Mild',
            '296.22': 'Major Depressive Disorder, Single Episode, Moderate',
            '296.23': 'Major Depressive Disorder, Single Episode, Severe',
            '300.00': 'Anxiety Disorder, Unspecified',
            '300.01': 'Panic Disorder Without Agoraphobia',
            '309.81': 'Posttraumatic Stress Disorder',
        },
        'modifiers': {
            '95': 'Synchronous telemedicine service',
            'GT': 'Via interactive audio and video telecommunications',
            'HK': 'Specialized mental health program',
            'HA': 'Child/adolescent program',
            'HO': 'Mental health service',
            'UC': 'Medicaid level of care',
        },
        'place_of_service': {
            '02': 'Telehealth provided other than in patient home',
            '10': 'Telehealth provided in patient home',
            '11': 'Office',
            '12': 'Home',
            '53': 'Community mental health center',
            '99': 'Other place of service',
        }
    }
    
    # ============================================================================
    # Geographic and Organizational Data (Synthetic)
    # ============================================================================
    
    GAZETTEERS = {
        'states': ['CA', 'NY', 'TX', 'FL', 'IL', 'OH', 'PA', 'MI', 'GA', 'NC'],
        'cities': ['Testville', 'Mocktown', 'Synthcity', 'Fakeburg', 'Demodale'],
        'payers': [
            'Synthetic Insurance Co',
            'Mock Health Plan',
            'Test Medical Group',
            'Demo Benefits Inc',
            'Fake Care Network'
        ],
        'clinic_names': [
            'Test Behavioral Health Center',
            'Synthetic Wellness Clinic',
            'Mock Mental Health Services',
            'Demo Counseling Center'
        ]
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
        
        return {
            'id': patient_id,
            'first_name': random.choice(first_names),
            'last_name': random.choice(last_names),
            'date_of_birth': '1990-01-01',
            'gender': random.choice(['Male', 'Female', 'Other']),
            'phone': '+1-555-0100',  # Reserved for testing
            'email': f'test-{patient_id}@synthetic-data.example',
            'address': {
                'street': f'{random.randint(100, 999)} Test Street',
                'city': random.choice(SyntheticDataStore.GAZETTEERS['cities']),
                'state': random.choice(SyntheticDataStore.GAZETTEERS['states']),
                'zip_code': '99999'  # Invalid ZIP for testing
            },
            'insurance': {
                'insurance_name': random.choice(SyntheticDataStore.GAZETTEERS['payers']),
                'policy_number': f'POL-{random.randint(100000, 999999)}',
                'group_number': f'GRP-{random.randint(1000, 9999)}',
                'subscriber_id': f'SUB-{random.randint(100000, 999999)}',
                'relationship_to_subscriber': 'Self',
                'effective_date': '2024-01-01',
                'expiration_date': '2024-12-31'
            },
            'notes': 'SYNTHETIC TEST DATA - Not a real patient'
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

