"""
Lean test suite for Medical Coding Engines

Tests the core functionality of diagnosis, procedure, and provider engines
"""
import pytest
from app.core.medical_coding.diagnosis_engine import DiagnosisCodingEngine
from app.core.medical_coding.procedure_engine import ProcedureCodingEngine
from app.core.medical_coding.provider_engine import ProviderFacilityEngine
from app.models.canonical_claim import ServiceContextObject


class TestDiagnosisCodingEngine:
    """Test diagnosis coding engine"""
    
    def test_simple_diagnosis_mapping(self):
        """Test basic DSM-5 to ICD-10 mapping"""
        engine = DiagnosisCodingEngine("test_clinic")
        
        context = {
            "service_context": ServiceContextObject(
                patient_id="pat123",
                clinic_id="test_clinic",
                encounter_id="enc123",
                patient_demographics={},
                insurance_info={},
                appointment_details={},
                clinical_diagnoses=[
                    "Major depressive disorder, recurrent, moderate",
                    "Generalized anxiety disorder"
                ],
                service_type="Individual Psychotherapy",
                rendering_provider_id="prov123",
                billing_provider_id="org123"
            ),
            "validation_errors": []
        }
        
        result = engine.process(context)
        
        assert "diagnoses" in result
        assert len(result["diagnoses"]) == 2
        assert result["diagnoses"][0].code == "F331"
        assert result["diagnoses"][0].pointer == "A"
        assert result["diagnoses"][1].code == "F411"
        assert result["diagnoses"][1].pointer == "B"
    
    def test_unrecognized_diagnosis_fallback(self):
        """Test fallback to F99 for unrecognized diagnoses"""
        engine = DiagnosisCodingEngine("test_clinic")
        
        context = {
            "service_context": ServiceContextObject(
                patient_id="pat123",
                clinic_id="test_clinic",
                encounter_id="enc123",
                patient_demographics={},
                insurance_info={},
                appointment_details={},
                clinical_diagnoses=["Some unknown condition"],
                service_type="Individual Psychotherapy",
                rendering_provider_id="prov123",
                billing_provider_id="org123"
            ),
            "validation_errors": []
        }
        
        result = engine.process(context)
        
        assert result["diagnoses"][0].code == "F99"
        assert len(result["validation_errors"]) > 0


class TestProcedureCodingEngine:
    """Test procedure coding engine"""
    
    def test_cpt_selection_45min_therapy(self):
        """Test CPT selection for 45-minute therapy"""
        engine = ProcedureCodingEngine("test_clinic")
        
        context = {
            "service_context": ServiceContextObject(
                patient_id="pat123",
                clinic_id="test_clinic",
                encounter_id="enc123",
                patient_demographics={},
                insurance_info={"payer_type": "Commercial"},
                appointment_details={
                    "date": "2024-01-15",
                    "duration": 45,
                    "modality": "In-Person",
                    "patient_location": "Office"
                },
                clinical_diagnoses=["Depression"],
                service_type="Individual Psychotherapy",
                rendering_provider_id="prov123",
                billing_provider_id="org123"
            ),
            "default_diagnosis_pointer": "A",
            "rendering_provider": {"npi": "1234567890"},
            "payer_info": {"type": "Commercial"},
            "validation_errors": []
        }
        
        result = engine.process(context)
        
        assert len(result["service_lines"]) == 1
        line = result["service_lines"][0]
        assert line.cpt_code == "90834"
        assert line.place_of_service == "11"  # Office
        assert len(line.modifiers) == 0  # No modifiers for in-person
    
    def test_telehealth_modifier_application(self):
        """Test modifier 95 for telehealth"""
        engine = ProcedureCodingEngine("test_clinic")
        
        context = {
            "service_context": ServiceContextObject(
                patient_id="pat123",
                clinic_id="test_clinic",
                encounter_id="enc123",
                patient_demographics={},
                insurance_info={"payer_type": "Commercial"},
                appointment_details={
                    "date": "2024-01-15",
                    "duration": 60,
                    "modality": "Telehealth (Audio/Video)",
                    "patient_location": "Home"
                },
                clinical_diagnoses=["Anxiety"],
                service_type="Individual Psychotherapy",
                rendering_provider_id="prov123",
                billing_provider_id="org123"
            ),
            "default_diagnosis_pointer": "A",
            "rendering_provider": {"npi": "1234567890"},
            "payer_info": {"type": "Commercial"},
            "validation_errors": []
        }
        
        result = engine.process(context)
        
        line = result["service_lines"][0]
        assert line.cpt_code == "90837"  # 60-minute code
        assert line.place_of_service == "10"  # Telehealth at home
        assert "95" in line.modifiers
    
    def test_pos_code_determination(self):
        """Test POS code logic for various scenarios"""
        engine = ProcedureCodingEngine("test_clinic")
        
        # Office visit
        assert engine._determine_pos_code("In-Person", "Office") == "11"
        
        # Home visit
        assert engine._determine_pos_code("In-Person", "Home") == "12"
        
        # Telehealth at home
        assert engine._determine_pos_code("Telehealth", "Home") == "10"
        
        # Telehealth at school
        assert engine._determine_pos_code("Telehealth", "School") == "02"


class TestProviderFacilityEngine:
    """Test provider and facility engine"""
    
    def test_insured_info_self(self):
        """Test insured info when patient is self"""
        engine = ProviderFacilityEngine("test_clinic")
        
        service_context = ServiceContextObject(
            patient_id="pat123",
            clinic_id="test_clinic",
            encounter_id="enc123",
            patient_demographics={
                "first_name": "John",
                "last_name": "Doe",
                "date_of_birth": "1980-01-01",
                "gender": "M"
            },
            insurance_info={
                "insurance_name": "Test Insurance",
                "subscriber_id": "SUB123",
                "relationship_to_subscriber": "self"
            },
            appointment_details={},
            clinical_diagnoses=[],
            service_type="Individual Psychotherapy",
            rendering_provider_id="prov123",
            billing_provider_id="org123"
        )
        
        insured_info = engine._get_insured_info(service_context)
        
        assert "Doe" in insured_info["name"]
        assert insured_info["member_id"] == "SUB123"
        assert insured_info["relationship_to_patient"] == "self"


def test_integration_orchestrator_flow():
    """Integration test: Full orchestrator flow"""
    from app.core.medical_coding.orchestrator import MedicalCodeOrchestrator
    
    service_context = ServiceContextObject(
        patient_id="pat123",
        clinic_id="test_clinic",
        encounter_id="enc123",
        patient_demographics={
            "first_name": "Jane",
            "last_name": "Smith",
            "date_of_birth": "1990-06-15",
            "gender": "F",
            "address": "123 Main St",
            "city": "Anytown",
            "state": "CA",
            "zip_code": "12345",
            "phone": "555-1234"
        },
        insurance_info={
            "insurance_name": "Blue Shield",
            "subscriber_id": "BS123456",
            "relationship_to_subscriber": "self",
            "payer_type": "Commercial"
        },
        appointment_details={
            "date": "2024-01-15",
            "duration": 45,
            "modality": "In-Person",
            "patient_location": "Office"
        },
        clinical_diagnoses=[
            "Major depressive disorder, recurrent, moderate"
        ],
        service_type="Individual Psychotherapy",
        rendering_provider_id="prov123",
        billing_provider_id="org123"
    )
    
    orchestrator = MedicalCodeOrchestrator("test_clinic")
    canonical_claim = orchestrator.process(service_context)
    
    # Assertions
    assert canonical_claim.claim_id is not None
    assert len(canonical_claim.diagnoses) == 1
    assert canonical_claim.diagnoses[0].code == "F331"
    assert len(canonical_claim.service_lines) == 1
    assert canonical_claim.service_lines[0].cpt_code == "90834"
    assert canonical_claim.service_lines[0].place_of_service == "11"
    assert canonical_claim.claim_totals.total_charges == 150.0
    assert len(canonical_claim.validation_errors) == 0

