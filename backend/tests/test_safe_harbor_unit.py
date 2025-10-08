"""
Unit Tests for Safe Harbor Module

Tests individual components and models in isolation.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from dataclasses import asdict

from app.core.data_impl.safe_harbor.models import (
    DeidentificationRequest,
    DeidentificationResponse,
    PHITransformation,
    PHIDetection
)
from app.core.data_impl.safe_harbor.config.safe_harbor_config import SafeHarborConfig
from app.core.data_impl.safe_harbor.deidentification_service import DeidentificationService
from app.core.data_core.safe_harbor_gateway import SafeHarborGateway


class TestSafeHarborModels:
    """Test Safe Harbor data models"""
    
    def test_deidentification_request_creation(self):
        """Test DeidentificationRequest model creation"""
        request = DeidentificationRequest(
            document_id="doc_123",
            tenant_id="clinic_abc",
            text_fields={"assessment": "Patient John Doe presents with anxiety"},
            options={"test_mode": True}
        )
        
        assert request.document_id == "doc_123"
        assert request.tenant_id == "clinic_abc"
        assert request.text_fields["assessment"] == "Patient John Doe presents with anxiety"
        assert request.options["test_mode"] is True
    
    def test_deidentification_request_minimal(self):
        """Test DeidentificationRequest with minimal required fields"""
        request = DeidentificationRequest(
            document_id="doc_456",
            tenant_id="clinic_xyz",
            text_fields={"notes": "Some clinical notes"}
        )
        
        assert request.document_id == "doc_456"
        assert request.tenant_id == "clinic_xyz"
        assert request.text_fields["notes"] == "Some clinical notes"
        assert request.options is None
    
    def test_phi_transformation_creation(self):
        """Test PHITransformation model creation"""
        transformation = PHITransformation(
            field_name="assessment",
            original_start_index=8,
            original_end_index=16,
            phi_type="PATIENT_NAME",
            pseudonym="[PATIENT_NAME_1]",
            detection_rule_id="gazetteer_lookup"
        )
        
        assert transformation.field_name == "assessment"
        assert transformation.original_start_index == 8
        assert transformation.original_end_index == 16
        assert transformation.phi_type == "PATIENT_NAME"
        assert transformation.pseudonym == "[PATIENT_NAME_1]"
        assert transformation.detection_rule_id == "gazetteer_lookup"
    
    def test_deidentification_response_success(self):
        """Test DeidentificationResponse for successful de-identification"""
        transformation = PHITransformation(
            field_name="assessment",
            original_start_index=8,
            original_end_index=16,
            phi_type="PATIENT_NAME",
            pseudonym="[PATIENT_NAME_1]",
            detection_rule_id="gazetteer_lookup"
        )
        
        response = DeidentificationResponse(
            document_id="doc_789",
            sanitized_text_fields={"assessment": "Patient [PATIENT_NAME_1] presents with anxiety"},
            transformations=[transformation],
            status="SUCCESS",
            metadata={"total_phi_found": 1, "phi_counts_by_type": {"PATIENT_NAME": 1}}
        )
        
        assert response.document_id == "doc_789"
        assert response.sanitized_text_fields["assessment"] == "Patient [PATIENT_NAME_1] presents with anxiety"
        assert len(response.transformations) == 1
        assert response.transformations[0].phi_type == "PATIENT_NAME"
        assert response.status == "SUCCESS"
        assert response.error_message is None
        assert response.metadata["total_phi_found"] == 1
    
    def test_deidentification_response_failure(self):
        """Test DeidentificationResponse for failed de-identification"""
        response = DeidentificationResponse(
            document_id="doc_fail",
            sanitized_text_fields={},
            transformations=[],
            status="FAILURE",
            error_message="Configuration error"
        )
        
        assert response.document_id == "doc_fail"
        assert response.sanitized_text_fields == {}
        assert response.transformations == []
        assert response.status == "FAILURE"
        assert response.error_message == "Configuration error"
    
    def test_phi_detection_creation(self):
        """Test PHIDetection model creation"""
        detection = PHIDetection(
            text="John Doe",
            start_index=8,
            end_index=16,
            phi_type="PATIENT_NAME",
            detection_rule_id="gazetteer_lookup",
            confidence=0.95,
            context={"source": "first_name_lookup"}
        )
        
        assert detection.text == "John Doe"
        assert detection.start_index == 8
        assert detection.end_index == 16
        assert detection.phi_type == "PATIENT_NAME"
        assert detection.detection_rule_id == "gazetteer_lookup"
        assert detection.confidence == 0.95
        assert detection.context["source"] == "first_name_lookup"


class TestSafeHarborConfig:
    """Test Safe Harbor configuration"""
    
    def test_default_config(self):
        """Test default configuration values"""
        config = SafeHarborConfig()
        
        assert config.enable_heuristics is True
        assert config.enable_abbreviation_expansion is False
        assert config.default_transformation == "PSEUDONYMIZE"
        assert config.redact_provider_names is True
        assert config.enable_cross_document_consistency is False
        
        # Check default transformations
        assert config.transformation_overrides["PHONE"] == "REDACT"
        assert config.transformation_overrides["EMAIL"] == "REDACT"
        assert config.transformation_overrides["SSN"] == "REDACT"
        assert config.transformation_overrides["DATE"] == "GENERALIZE"
        assert config.transformation_overrides["AGE"] == "GENERALIZE"
        assert config.transformation_overrides["PATIENT_NAME"] == "PSEUDONYMIZE"
        assert config.transformation_overrides["CITY"] == "PSEUDONYMIZE"
    
    def test_custom_config(self):
        """Test custom configuration overrides"""
        custom_config = {
            "enable_heuristics": False,
            "enable_abbreviation_expansion": True,
            "default_transformation": "REDACT",
            "redact_provider_names": False,
            "enable_cross_document_consistency": True,
            "transformation_overrides": {
                "PHONE": "GENERALIZE",
                "PATIENT_NAME": "REDACT"
            }
        }
        
        config = SafeHarborConfig(custom_config)
        
        assert config.enable_heuristics is False
        assert config.enable_abbreviation_expansion is True
        assert config.default_transformation == "REDACT"
        assert config.redact_provider_names is False
        assert config.enable_cross_document_consistency is True
        
        # Check overrides
        assert config.transformation_overrides["PHONE"] == "GENERALIZE"
        assert config.transformation_overrides["PATIENT_NAME"] == "REDACT"
        # Check that other defaults are preserved
        assert config.transformation_overrides["EMAIL"] == "REDACT"
        assert config.transformation_overrides["SSN"] == "REDACT"
    
    def test_get_transformation_strategy(self):
        """Test getting transformation strategy for PHI types"""
        config = SafeHarborConfig()
        
        # Test known PHI types
        assert config.get_transformation_strategy("PHONE") == "REDACT"
        assert config.get_transformation_strategy("PATIENT_NAME") == "PSEUDONYMIZE"
        assert config.get_transformation_strategy("DATE") == "GENERALIZE"
        
        # Test unknown PHI type (should use default)
        assert config.get_transformation_strategy("UNKNOWN_TYPE") == "PSEUDONYMIZE"
    
    def test_get_transformation_strategy_with_custom_default(self):
        """Test transformation strategy with custom default"""
        config = SafeHarborConfig({"default_transformation": "REDACT"})
        
        assert config.get_transformation_strategy("UNKNOWN_TYPE") == "REDACT"
        assert config.get_transformation_strategy("PHONE") == "REDACT"  # Still overridden


class TestSafeHarborGateway:
    """Test Safe Harbor Gateway interface"""
    
    def test_gateway_initialization_default(self):
        """Test gateway initialization with default config"""
        gateway = SafeHarborGateway()
        
        assert gateway.service is not None
        assert isinstance(gateway.service, DeidentificationService)
    
    def test_gateway_initialization_custom_config(self):
        """Test gateway initialization with custom config"""
        custom_config = SafeHarborConfig({"enable_heuristics": False})
        gateway = SafeHarborGateway(config=custom_config)
        
        assert gateway.service is not None
        assert gateway.service.config.enable_heuristics is False
    
    @patch('app.core.data_impl.safe_harbor.deidentification_service.DeidentificationService.deidentify')
    def test_deidentify_clinical_note(self, mock_deidentify):
        """Test deidentify_clinical_note method"""
        # Setup mock response
        mock_response = DeidentificationResponse(
            document_id="test_doc",
            sanitized_text_fields={"assessment": "Patient [PATIENT_NAME_1] presents with anxiety"},
            status="SUCCESS"
        )
        mock_deidentify.return_value = mock_response
        
        gateway = SafeHarborGateway()
        
        response = gateway.deidentify_clinical_note(
            document_id="test_doc",
            tenant_id="test_clinic",
            assessment="Patient John Doe presents with anxiety",
            diagnosis="Generalized Anxiety Disorder",
            treatment_plan="Start CBT sessions"
        )
        
        # Verify service was called correctly
        mock_deidentify.assert_called_once()
        call_args = mock_deidentify.call_args[0][0]  # First positional argument
        
        assert call_args.document_id == "test_doc"
        assert call_args.tenant_id == "test_clinic"
        assert call_args.text_fields["assessment"] == "Patient John Doe presents with anxiety"
        assert call_args.text_fields["diagnosis"] == "Generalized Anxiety Disorder"
        assert call_args.text_fields["treatment_plan"] == "Start CBT sessions"
        
        # Verify response
        assert response.status == "SUCCESS"
        assert response.sanitized_text_fields["assessment"] == "Patient [PATIENT_NAME_1] presents with anxiety"
    
    @patch('app.core.data_impl.safe_harbor.deidentification_service.DeidentificationService.deidentify')
    def test_deidentify_text_fields(self, mock_deidentify):
        """Test deidentify_text_fields method"""
        mock_response = DeidentificationResponse(
            document_id="test_doc",
            sanitized_text_fields={"custom_field": "Sanitized content"},
            status="SUCCESS"
        )
        mock_deidentify.return_value = mock_response
        
        gateway = SafeHarborGateway()
        
        text_fields = {"custom_field": "Original content with PHI"}
        response = gateway.deidentify_text_fields(
            document_id="test_doc",
            tenant_id="test_clinic",
            text_fields=text_fields,
            options={"test_mode": True}
        )
        
        # Verify service was called correctly
        mock_deidentify.assert_called_once()
        call_args = mock_deidentify.call_args[0][0]
        
        assert call_args.document_id == "test_doc"
        assert call_args.tenant_id == "test_clinic"
        assert call_args.text_fields["custom_field"] == "Original content with PHI"
        assert call_args.options["test_mode"] is True
    
    @patch('app.core.data_impl.safe_harbor.deidentification_service.DeidentificationService.deidentify')
    def test_get_safe_session_data_success(self, mock_deidentify):
        """Test get_safe_session_data with successful de-identification"""
        mock_response = DeidentificationResponse(
            document_id="session_123",
            sanitized_text_fields={
                "assessment": "Patient [PATIENT_NAME_1] presents with anxiety",
                "diagnosis": "Generalized Anxiety Disorder"
            },
            status="SUCCESS"
        )
        mock_deidentify.return_value = mock_response
        
        gateway = SafeHarborGateway()
        
        session_data = {
            "id": "session_123",
            "clinic_id": "clinic_abc",
            "patient_id": "patient_456",
            "doctor_id": "doctor_789",
            "assessment": "Patient John Doe presents with anxiety",
            "diagnosis": "Generalized Anxiety Disorder",
            "treatment_plan": "Start CBT sessions",
            "other_field": "should be preserved"
        }
        
        safe_data = gateway.get_safe_session_data(session_data)
        
        # Verify PHI identifiers removed
        assert "patient_id" not in safe_data
        assert "doctor_id" not in safe_data
        
        # Verify text fields sanitized
        assert safe_data["assessment"] == "Patient [PATIENT_NAME_1] presents with anxiety"
        assert safe_data["diagnosis"] == "Generalized Anxiety Disorder"
        
        # Verify other fields preserved
        assert safe_data["id"] == "session_123"
        assert safe_data["clinic_id"] == "clinic_abc"
        assert safe_data["other_field"] == "should be preserved"
    
    @patch('app.core.data_impl.safe_harbor.deidentification_service.DeidentificationService.deidentify')
    def test_get_safe_session_data_failure(self, mock_deidentify):
        """Test get_safe_session_data with failed de-identification"""
        mock_response = DeidentificationResponse(
            document_id="session_123",
            sanitized_text_fields={},
            status="FAILURE",
            error_message="De-identification failed"
        )
        mock_deidentify.return_value = mock_response
        
        gateway = SafeHarborGateway()
        
        session_data = {
            "id": "session_123",
            "clinic_id": "clinic_abc",
            "patient_id": "patient_456",
            "assessment": "Patient John Doe presents with anxiety"
        }
        
        safe_data = gateway.get_safe_session_data(session_data)
        
        # Should return empty dict on failure (fail-closed)
        assert safe_data == {}
    
    def test_get_safe_session_data_empty(self):
        """Test get_safe_session_data with empty session data"""
        gateway = SafeHarborGateway()
        
        # Test with None
        assert gateway.get_safe_session_data(None) is None
        
        # Test with empty dict
        assert gateway.get_safe_session_data({}) == {}
        
        # Test with no text fields
        session_data = {
            "id": "session_123",
            "clinic_id": "clinic_abc",
            "patient_id": "patient_456"
        }
        assert gateway.get_safe_session_data(session_data) == session_data


class TestDeidentificationService:
    """Test DeidentificationService core functionality"""
    
    @patch('app.core.data_impl.safe_harbor.deidentification_service.PseudonymizationEngine')
    @patch('app.core.data_impl.safe_harbor.deidentification_service.PipelineOrchestrator')
    @patch('app.core.data_impl.safe_harbor.deidentification_service.Logger')
    def test_deidentify_success(self, mock_logger, mock_pipeline_class, mock_pseudo_class):
        """Test successful de-identification"""
        # Setup mocks
        mock_pseudo_engine = Mock()
        mock_pseudo_engine.get_stats.return_value = {"total_pseudonyms": 2}
        
        mock_pipeline = Mock()
        mock_pipeline.process_text.return_value = (
            "Patient [PATIENT_NAME_1] presents with anxiety",
            [
                PHITransformation(
                    field_name="assessment",
                    original_start_index=8,
                    original_end_index=16,
                    phi_type="PATIENT_NAME",
                    pseudonym="[PATIENT_NAME_1]",
                    detection_rule_id="gazetteer_lookup"
                )
            ]
        )
        
        mock_pseudo_class.return_value = mock_pseudo_engine
        mock_pipeline_class.return_value = mock_pipeline
        
        # Test service
        service = DeidentificationService()
        request = DeidentificationRequest(
            document_id="test_doc",
            tenant_id="test_clinic",
            text_fields={"assessment": "Patient John Doe presents with anxiety"}
        )
        
        response = service.deidentify(request)
        
        # Verify response
        assert response.status == "SUCCESS"
        assert response.document_id == "test_doc"
        assert response.sanitized_text_fields["assessment"] == "Patient [PATIENT_NAME_1] presents with anxiety"
        assert len(response.transformations) == 1
        assert response.transformations[0].phi_type == "PATIENT_NAME"
        assert response.metadata["total_phi_found"] == 1
        assert response.metadata["phi_counts_by_type"]["PATIENT_NAME"] == 1
        
        # Verify logging was called
        mock_logger.log.assert_called_once()
    
    @patch('app.core.data_impl.safe_harbor.deidentification_service.PseudonymizationEngine')
    @patch('app.core.data_impl.safe_harbor.deidentification_service.PipelineOrchestrator')
    @patch('app.core.data_impl.safe_harbor.deidentification_service.Logger')
    def test_deidentify_failure(self, mock_logger, mock_pipeline_class, mock_pseudo_class):
        """Test failed de-identification"""
        # Setup mocks to raise exception
        mock_pseudo_class.side_effect = Exception("Configuration error")
        
        service = DeidentificationService()
        request = DeidentificationRequest(
            document_id="test_doc",
            tenant_id="test_clinic",
            text_fields={"assessment": "Patient John Doe presents with anxiety"}
        )
        
        response = service.deidentify(request)
        
        # Verify failure response
        assert response.status == "FAILURE"
        assert response.document_id == "test_doc"
        assert response.sanitized_text_fields == {}
        assert response.transformations == []
        assert "Configuration error" in response.error_message
        
        # Verify error logging was called
        mock_logger.log.assert_called_once()
    
    def test_count_phi_by_type(self):
        """Test _count_phi_by_type helper method"""
        service = DeidentificationService()
        
        transformations = [
            PHITransformation("field1", 0, 5, "PATIENT_NAME", "[NAME_1]", "rule1"),
            PHITransformation("field1", 10, 15, "PHONE", "[PHONE_REDACTED]", "rule2"),
            PHITransformation("field2", 0, 5, "PATIENT_NAME", "[NAME_2]", "rule1"),
            PHITransformation("field2", 10, 15, "EMAIL", "[EMAIL_REDACTED]", "rule3")
        ]
        
        counts = service._count_phi_by_type(transformations)
        
        assert counts["PATIENT_NAME"] == 2
        assert counts["PHONE"] == 1
        assert counts["EMAIL"] == 1
        assert len(counts) == 3
    
    def test_count_phi_by_type_empty(self):
        """Test _count_phi_by_type with empty list"""
        service = DeidentificationService()
        counts = service._count_phi_by_type([])
        assert counts == {}


if __name__ == "__main__":
    pytest.main([__file__])
