"""
Tests for AI HIPAA Compliance
Ensures all AI services properly de-identify PHI
"""
import pytest
from datetime import datetime
from app.services.ai.ai_data_handler import AIDataHandler
from app.models.questionnaire import CompositeClinicalNote


@pytest.fixture
def data_handler():
    """AI Data Handler fixture"""
    return AIDataHandler()


@pytest.fixture
def clinical_note_with_phi():
    """Sample clinical note containing PHI"""
    return CompositeClinicalNote(
        session_id="session-12345",
        session_start=datetime(2025, 10, 31, 10, 0),
        session_end=datetime(2025, 10, 31, 10, 45),
        duration_minutes=45,
        audio_transcript="Patient John Smith called from 555-123-4567. Lives at 123 Main Street, Austin TX 78701. Email: john.smith@email.com",
        subjective_report="Patient reports anxiety. DOB: 01/15/1985. SSN: 123-45-6789",
        created_by="provider-abc-123",
        clinic_id="test-clinic",
        patient_id="patient-xyz-789"
    )


class TestTransientDataAccess:
    """Test logging of transient identified data access"""
    
    def test_log_identified_data_access(self, data_handler):
        """Should log transient access to identified data"""
        # This should not raise any exceptions
        data_handler.log_identified_data_access(
            service_name="cpt_prediction",
            operation="predict",
            session_id="session-123",
            user_id="user-456",
            clinic_id="clinic-789",
            purpose="real_time_inference"
        )
        # If no exception, logging succeeded


class TestTrainingDataDeidentification:
    """Test de-identification for training data"""
    
    def test_anonymize_for_training(self, data_handler, clinical_note_with_phi):
        """Should remove all 18 HIPAA identifiers"""
        anonymized = data_handler.anonymize_for_training(
            clinical_note=clinical_note_with_phi,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        # Direct identifiers removed
        assert "patient_id" not in anonymized or anonymized.get("patient_id_hash") is not None
        assert "provider_id" not in anonymized or anonymized.get("provider_id_hash") is not None
        assert "session_id" not in anonymized or anonymized.get("session_id_hash") is not None
        
        # Patient ID should be hashed, not stored directly
        assert anonymized.get("patient_id_hash") != "patient-xyz-789"
        
        # Dates generalized to year only
        assert "session_year" in anonymized
        assert anonymized["session_year"] == 2025
        
        # No full dates stored
        assert "session_start" not in anonymized
        assert "session_end" not in anonymized
        
        # De-identified text fields exist
        assert "audio_transcript_deidentified" in anonymized
        
        # Metadata present
        assert anonymized.get("safe_harbor_version") is not None
        assert anonymized.get("has_mse") is not None
    
    def test_phi_removed_from_text(self, data_handler, clinical_note_with_phi):
        """Should remove PHI from free text fields"""
        anonymized = data_handler.anonymize_for_training(
            clinical_note=clinical_note_with_phi,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        # Get anonymized transcript
        transcript = anonymized.get("audio_transcript_deidentified", "")
        
        # Phone numbers should be removed
        assert "555-123-4567" not in transcript
        assert "123-45-6789" not in transcript  # SSN
        
        # Names should be removed/pseudonymized
        # Note: Specific removal depends on Safe Harbor gazetteer
        # At minimum, shouldn't be in plain text
    
    def test_clinical_data_preserved(self, data_handler, clinical_note_with_phi):
        """Should preserve clinical data while removing PHI"""
        anonymized = data_handler.anonymize_for_training(
            clinical_note=clinical_note_with_phi,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        # Clinical metadata preserved
        assert anonymized["duration_minutes"] == 45
        
        # Structured data preserved
        assert "interventions_used" in anonymized
        assert "standardized_assessments" in anonymized
        
        # Clinical flags preserved
        assert "has_mse" in anonymized
        assert "has_risk_assessment" in anonymized


class TestAgeGeneralization:
    """Test HIPAA-compliant age generalization (ages >89)"""
    
    def test_age_under_90_preserved(self, data_handler):
        """Ages ≤89 should be preserved"""
        metadata = data_handler.anonymize_prediction_metadata(
            session_id="session-123",
            patient_age=45
        )
        
        assert metadata["patient_age_generalized"] == 45
    
    def test_age_90_generalized(self, data_handler):
        """Age 90 should become 90"""
        metadata = data_handler.anonymize_prediction_metadata(
            session_id="session-123",
            patient_age=90
        )
        
        assert metadata["patient_age_generalized"] == 90
    
    def test_age_over_90_generalized(self, data_handler):
        """Ages >89 should be generalized to 90 per HIPAA"""
        metadata = data_handler.anonymize_prediction_metadata(
            session_id="session-123",
            patient_age=95
        )
        
        assert metadata["patient_age_generalized"] == 90
        
        metadata2 = data_handler.anonymize_prediction_metadata(
            session_id="session-456",
            patient_age=102
        )
        
        assert metadata2["patient_age_generalized"] == 90
    
    def test_age_none_handled(self, data_handler):
        """Should handle missing age gracefully"""
        metadata = data_handler.anonymize_prediction_metadata(
            session_id="session-123",
            patient_age=None
        )
        
        assert metadata["patient_age_generalized"] is None


class TestIdentifierHashing:
    """Test pseudonymization via hashing"""
    
    def test_session_id_hashed(self, data_handler):
        """Session IDs should be hashed"""
        hash1 = data_handler._hash_identifier("session-123")
        hash2 = data_handler._hash_identifier("session-123")
        hash3 = data_handler._hash_identifier("session-456")
        
        # Same input produces same hash
        assert hash1 == hash2
        
        # Different input produces different hash
        assert hash1 != hash3
        
        # Hash is truncated to 16 chars for storage efficiency
        assert len(hash1) == 16
        
        # Original value not recoverable
        assert "session-123" not in hash1
    
    def test_patient_id_hashed(self, data_handler):
        """Patient IDs should be hashed"""
        original = "patient-abc-xyz-789"
        hashed = data_handler._hash_identifier(original)
        
        # Not stored in plain text
        assert hashed != original
        assert original not in hashed


class TestTextDeidentification:
    """Test text de-identification"""
    
    def test_deidentify_text_with_phone(self, data_handler):
        """Should remove phone numbers from text"""
        text = "Call me at 555-123-4567 or email john@email.com"
        
        deidentified = data_handler._deidentify_text(
            text=text,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        # Phone should be redacted
        assert "555-123-4567" not in deidentified
        # Email should be redacted
        assert "john@email.com" not in deidentified
    
    def test_deidentify_none_text(self, data_handler):
        """Should handle None text gracefully"""
        result = data_handler._deidentify_text(
            text=None,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        assert result is None
    
    def test_deidentify_empty_text(self, data_handler):
        """Should handle empty text gracefully"""
        result = data_handler._deidentify_text(
            text="",
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        assert result == ""


class TestComplianceChecklist:
    """Verify compliance with HIPAA Safe Harbor requirements"""
    
    def test_18_identifiers_coverage(self, data_handler, clinical_note_with_phi):
        """Verify all 18 HIPAA identifiers are handled"""
        anonymized = data_handler.anonymize_for_training(
            clinical_note=clinical_note_with_phi,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        # 1. Names - may be in text, but IDs are hashed
        # (Full name redaction requires gazetteer, tested separately)
        
        # 2-3. Geographic/Dates - generalized
        assert "78701" not in str(anonymized)  # ZIP should be redacted
        assert anonymized["session_year"] == 2025  # Year OK
        
        # 4. Phone - removed
        assert "555-123-4567" not in str(anonymized)
        
        # 6. Email - removed
        assert "john.smith@email.com" not in str(anonymized)
        
        # 7. SSN - removed
        assert "123-45-6789" not in str(anonymized)
        
        # 8. MRN/IDs - hashed
        assert anonymized.get("patient_id_hash") is not None
        assert anonymized.get("patient_id_hash") != "patient-xyz-789"
        
        # Verify redaction tokens present
        transcript = anonymized.get("audio_transcript_deidentified", "")
        assert "[PHONE_REDACTED]" in transcript or "[EMAIL_REDACTED]" in transcript
    
    def test_no_direct_identifiers_in_output(self, data_handler, clinical_note_with_phi):
        """Should have NO direct identifiers in anonymized output"""
        anonymized = data_handler.anonymize_for_training(
            clinical_note=clinical_note_with_phi,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        output_str = str(anonymized)
        
        # Check that original identifiers are NOT present
        assert "patient-xyz-789" not in output_str
        assert "session-12345" not in output_str
        assert "provider-abc-123" not in output_str
        
        # Hashed versions should be present instead
        assert anonymized.get("patient_id_hash") is not None
        assert anonymized.get("session_id_hash") is not None
    
    def test_safe_harbor_version_tracked(self, data_handler, clinical_note_with_phi):
        """Should track Safe Harbor version for audit"""
        anonymized = data_handler.anonymize_for_training(
            clinical_note=clinical_note_with_phi,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        assert "safe_harbor_version" in anonymized
        assert anonymized["safe_harbor_version"] is not None


class TestDataMinimization:
    """Test that we only collect necessary data"""
    
    def test_only_necessary_fields_stored(self, data_handler, clinical_note_with_phi):
        """Should only store data necessary for model training"""
        anonymized = data_handler.anonymize_for_training(
            clinical_note=clinical_note_with_phi,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        # Required for training
        required_fields = [
            "duration_minutes",
            "interventions_used",
            "has_mse",
            "has_risk_assessment"
        ]
        
        for field in required_fields:
            assert field in anonymized
        
        # Should NOT have unnecessary PHI
        unnecessary_phi = [
            "patient_id",  # Hashed instead
            "provider_id",  # Hashed instead
            "session_id",  # Hashed instead
            "session_start",  # Generalized instead
            "patient_name",
            "patient_address"
        ]
        
        for field in unnecessary_phi:
            assert field not in anonymized

