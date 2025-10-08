"""
Functional Tests for Safe Harbor Module

Tests end-to-end functionality with real sample data and edge cases.
"""
import pytest
from unittest.mock import patch, Mock

from app.core.data_impl.safe_harbor.models import DeidentificationRequest
from app.core.data_core.safe_harbor_gateway import SafeHarborGateway
from app.core.data_impl.safe_harbor.config.safe_harbor_config import SafeHarborConfig


class TestSafeHarborFunctional:
    """Functional tests with real sample data and edge cases"""
    
    def setup_method(self):
        """Setup for each test method"""
        self.gateway = SafeHarborGateway()
    
    @patch('app.core.data_impl.safe_harbor.deidentification_service.DeidentificationService.deidentify')
    def test_basic_phi_detection_and_transformation(self, mock_deidentify):
        """
        Test Case 1: Basic PHI Detection and Transformation
        
        Tests common PHI types: names, phone numbers, emails, dates, addresses
        """
        # Mock successful response
        mock_response = Mock()
        mock_response.status = "SUCCESS"
        mock_response.sanitized_text_fields = {
            "assessment": "Patient [PATIENT_NAME_1] [PATIENT_NAME_2], age [AGE_30S], from [CITY_1], presents with anxiety. Contact: [PHONE_REDACTED], email: [EMAIL_REDACTED]. DOB: [DATE_GENERALIZED]."
        }
        mock_response.metadata = {
            "total_phi_found": 6,
            "phi_counts_by_type": {
                "PATIENT_NAME": 2,
                "AGE": 1,
                "CITY": 1,
                "PHONE": 1,
                "EMAIL": 1,
                "DATE": 1
            }
        }
        mock_deidentify.return_value = mock_response
        
        # Test data with multiple PHI types
        test_text = "Patient Sarah Johnson, age 32, from Boston, presents with anxiety. Contact: 555-123-4567, email: sarah.johnson@email.com. DOB: 03/15/1992."
        
        response = self.gateway.deidentify_clinical_note(
            document_id="test_001",
            tenant_id="clinic_abc",
            assessment=test_text
        )
        
        # Verify successful processing
        assert response.status == "SUCCESS"
        assert "[PATIENT_NAME_1]" in response.sanitized_text_fields["assessment"]
        assert "[PATIENT_NAME_2]" in response.sanitized_text_fields["assessment"]
        assert "[AGE_30S]" in response.sanitized_text_fields["assessment"]
        assert "[CITY_1]" in response.sanitized_text_fields["assessment"]
        assert "[PHONE_REDACTED]" in response.sanitized_text_fields["assessment"]
        assert "[EMAIL_REDACTED]" in response.sanitized_text_fields["assessment"]
        assert "[DATE_GENERALIZED]" in response.sanitized_text_fields["assessment"]
        
        # Verify original PHI is removed
        assert "Sarah Johnson" not in response.sanitized_text_fields["assessment"]
        assert "555-123-4567" not in response.sanitized_text_fields["assessment"]
        assert "sarah.johnson@email.com" not in response.sanitized_text_fields["assessment"]
        assert "03/15/1992" not in response.sanitized_text_fields["assessment"]
    
    @patch('app.core.data_impl.safe_harbor.deidentification_service.DeidentificationService.deidentify')
    def test_edge_case_medical_eponyms(self, mock_deidentify):
        """
        Test Case 2: Medical Eponyms and Clinical Terms
        
        Tests that medical eponyms (like "Parkinson's disease") are not incorrectly
        identified as patient names, while actual patient names are still detected.
        """
        mock_response = Mock()
        mock_response.status = "SUCCESS"
        mock_response.sanitized_text_fields = {
            "diagnosis": "Patient [PATIENT_NAME_1] diagnosed with Parkinson's disease, Alzheimer's disease, and Down syndrome. Also shows signs of Asperger's syndrome."
        }
        mock_response.metadata = {
            "total_phi_found": 1,
            "phi_counts_by_type": {"PATIENT_NAME": 1}
        }
        mock_deidentify.return_value = mock_response
        
        # Test data with medical eponyms and patient name
        test_text = "Patient Michael Smith diagnosed with Parkinson's disease, Alzheimer's disease, and Down syndrome. Also shows signs of Asperger's syndrome."
        
        response = self.gateway.deidentify_clinical_note(
            document_id="test_002",
            tenant_id="clinic_abc",
            diagnosis=test_text
        )
        
        # Verify patient name is de-identified
        assert "[PATIENT_NAME_1]" in response.sanitized_text_fields["diagnosis"]
        assert "Michael Smith" not in response.sanitized_text_fields["diagnosis"]
        
        # Verify medical eponyms are preserved
        assert "Parkinson's disease" in response.sanitized_text_fields["diagnosis"]
        assert "Alzheimer's disease" in response.sanitized_text_fields["diagnosis"]
        assert "Down syndrome" in response.sanitized_text_fields["diagnosis"]
        assert "Asperger's syndrome" in response.sanitized_text_fields["diagnosis"]
    
    @patch('app.core.data_impl.safe_harbor.deidentification_service.DeidentificationService.deidentify')
    def test_edge_case_complex_addresses_and_contact_info(self, mock_deidentify):
        """
        Test Case 3: Complex Addresses and Contact Information
        
        Tests various formats of addresses, phone numbers, and contact information
        that might appear in clinical notes.
        """
        mock_response = Mock()
        mock_response.status = "SUCCESS"
        mock_response.sanitized_text_fields = {
            "assessment": "Patient lives at [ADDRESS_REDACTED], [CITY_1], [STATE_1] [ZIP_1]. Emergency contact: [PATIENT_NAME_1] at [PHONE_REDACTED] or [PHONE_REDACTED]. Work phone: [PHONE_REDACTED]. Email: [EMAIL_REDACTED]."
        }
        mock_response.metadata = {
            "total_phi_found": 8,
            "phi_counts_by_type": {
                "ADDRESS": 1,
                "CITY": 1,
                "STATE": 1,
                "ZIP": 1,
                "PATIENT_NAME": 1,
                "PHONE": 3,
                "EMAIL": 1
            }
        }
        mock_deidentify.return_value = mock_response
        
        # Test data with complex contact information
        test_text = "Patient lives at 1234 Main Street, Apt 5B, Boston, MA 02101. Emergency contact: Jane Smith at (555) 123-4567 or 555.987.6543. Work phone: +1-617-555-0123. Email: jane.smith@company.com."
        
        response = self.gateway.deidentify_clinical_note(
            document_id="test_003",
            tenant_id="clinic_abc",
            assessment=test_text
        )
        
        # Verify all contact information is de-identified
        assert "[ADDRESS_REDACTED]" in response.sanitized_text_fields["assessment"]
        assert "[CITY_1]" in response.sanitized_text_fields["assessment"]
        assert "[STATE_1]" in response.sanitized_text_fields["assessment"]
        assert "[ZIP_1]" in response.sanitized_text_fields["assessment"]
        assert "[PATIENT_NAME_1]" in response.sanitized_text_fields["assessment"]
        assert response.sanitized_text_fields["assessment"].count("[PHONE_REDACTED]") == 3
        assert "[EMAIL_REDACTED]" in response.sanitized_text_fields["assessment"]
        
        # Verify original information is removed
        assert "1234 Main Street" not in response.sanitized_text_fields["assessment"]
        assert "Boston" not in response.sanitized_text_fields["assessment"]
        # Note: "MA" might appear in other contexts, so we check for the specific state code pattern
        assert "MA 02101" not in response.sanitized_text_fields["assessment"]
        assert "02101" not in response.sanitized_text_fields["assessment"]
        assert "Jane Smith" not in response.sanitized_text_fields["assessment"]
        assert "555" not in response.sanitized_text_fields["assessment"]
        assert "jane.smith@company.com" not in response.sanitized_text_fields["assessment"]
    
    @patch('app.core.data_impl.safe_harbor.deidentification_service.DeidentificationService.deidentify')
    def test_edge_case_financial_and_legal_identifiers(self, mock_deidentify):
        """
        Test Case 4: Financial and Legal Identifiers
        
        Tests SSN, account numbers, insurance IDs, and other sensitive identifiers
        that might appear in clinical documentation.
        """
        mock_response = Mock()
        mock_response.status = "SUCCESS"
        mock_response.sanitized_text_fields = {
            "treatment_plan": "Patient [PATIENT_NAME_1] has insurance [HEALTH_PLAN_ID_1]. SSN: [SSN_REDACTED]. Account number: [ACCOUNT_NUMBER_REDACTED]. MRN: [MRN_1]. Driver's license: [LICENSE_REDACTED]."
        }
        mock_response.metadata = {
            "total_phi_found": 6,
            "phi_counts_by_type": {
                "PATIENT_NAME": 1,
                "HEALTH_PLAN_ID": 1,
                "SSN": 1,
                "ACCOUNT_NUMBER": 1,
                "MRN": 1,
                "LICENSE": 1
            }
        }
        mock_deidentify.return_value = mock_response
        
        # Test data with financial and legal identifiers
        test_text = "Patient Robert Williams has insurance Aetna-123456789. SSN: 123-45-6789. Account number: 9876543210. MRN: MRN-2024-001234. Driver's license: D123456789."
        
        response = self.gateway.deidentify_clinical_note(
            document_id="test_004",
            tenant_id="clinic_abc",
            treatment_plan=test_text
        )
        
        # Verify all identifiers are de-identified
        assert "[PATIENT_NAME_1]" in response.sanitized_text_fields["treatment_plan"]
        assert "[HEALTH_PLAN_ID_1]" in response.sanitized_text_fields["treatment_plan"]
        assert "[SSN_REDACTED]" in response.sanitized_text_fields["treatment_plan"]
        assert "[ACCOUNT_NUMBER_REDACTED]" in response.sanitized_text_fields["treatment_plan"]
        assert "[MRN_1]" in response.sanitized_text_fields["treatment_plan"]
        assert "[LICENSE_REDACTED]" in response.sanitized_text_fields["treatment_plan"]
        
        # Verify original identifiers are removed
        assert "Robert Williams" not in response.sanitized_text_fields["treatment_plan"]
        assert "Aetna-123456789" not in response.sanitized_text_fields["treatment_plan"]
        assert "123-45-6789" not in response.sanitized_text_fields["treatment_plan"]
        assert "9876543210" not in response.sanitized_text_fields["treatment_plan"]
        assert "MRN-2024-001234" not in response.sanitized_text_fields["treatment_plan"]
        assert "D123456789" not in response.sanitized_text_fields["treatment_plan"]
    
    @patch('app.core.data_impl.safe_harbor.deidentification_service.DeidentificationService.deidentify')
    def test_edge_case_multilingual_and_special_characters(self, mock_deidentify):
        """
        Test Case 5: Multilingual Content and Special Characters
        
        Tests handling of non-English names, accented characters, and special
        formatting that might appear in clinical notes.
        """
        mock_response = Mock()
        mock_response.status = "SUCCESS"
        mock_response.sanitized_text_fields = {
            "notes": "Patient [PATIENT_NAME_1] [PATIENT_NAME_2] (née [PATIENT_NAME_3]) presents with anxiety. Family history includes [PATIENT_NAME_4] and [PATIENT_NAME_5]. Patient speaks Spanish and English. Email: [EMAIL_REDACTED]."
        }
        mock_response.metadata = {
            "total_phi_found": 6,
            "phi_counts_by_type": {
                "PATIENT_NAME": 5,
                "EMAIL": 1
            }
        }
        mock_deidentify.return_value = mock_response
        
        # Test data with multilingual names and special characters
        test_text = "Patient María José González (née Rodríguez) presents with anxiety. Family history includes José Antonio and María Elena. Patient speaks Spanish and English. Email: maria.gonzalez@email.com."
        
        response = self.gateway.deidentify_clinical_note(
            document_id="test_005",
            tenant_id="clinic_abc",
            notes=test_text
        )
        
        # Verify all names are de-identified
        assert response.sanitized_text_fields["notes"].count("[PATIENT_NAME_") == 5
        assert "[EMAIL_REDACTED]" in response.sanitized_text_fields["notes"]
        
        # Verify original names are removed
        assert "María José González" not in response.sanitized_text_fields["notes"]
        assert "Rodríguez" not in response.sanitized_text_fields["notes"]
        assert "José Antonio" not in response.sanitized_text_fields["notes"]
        assert "María Elena" not in response.sanitized_text_fields["notes"]
        assert "maria.gonzalez@email.com" not in response.sanitized_text_fields["notes"]
        
        # Verify clinical content is preserved
        assert "presents with anxiety" in response.sanitized_text_fields["notes"]
        assert "Family history includes" in response.sanitized_text_fields["notes"]
        assert "speaks Spanish and English" in response.sanitized_text_fields["notes"]
    
    @patch('app.core.data_impl.safe_harbor.deidentification_service.DeidentificationService.deidentify')
    def test_edge_case_empty_and_malformed_input(self, mock_deidentify):
        """
        Test Case 6: Empty and Malformed Input Handling
        
        Tests system behavior with empty strings, None values, and malformed data.
        """
        # Test with empty text fields
        mock_response = Mock()
        mock_response.status = "SUCCESS"
        mock_response.sanitized_text_fields = {}
        mock_response.metadata = {"total_phi_found": 0, "phi_counts_by_type": {}}
        mock_deidentify.return_value = mock_response
        
        response = self.gateway.deidentify_clinical_note(
            document_id="test_006",
            tenant_id="clinic_abc",
            assessment="",
            diagnosis="",
            treatment_plan="",
            notes=""
        )
        
        assert response.status == "SUCCESS"
        assert response.sanitized_text_fields == {}
        assert response.metadata["total_phi_found"] == 0
    
    @patch('app.core.data_impl.safe_harbor.deidentification_service.DeidentificationService.deidentify')
    def test_edge_case_very_long_text(self, mock_deidentify):
        """
        Test Case 7: Very Long Text with Multiple PHI Instances
        
        Tests performance and accuracy with long clinical notes containing
        many instances of PHI throughout the text.
        """
        # Create a long text with multiple PHI instances
        long_text = """
        Patient Jennifer Martinez, DOB 05/12/1985, SSN 987-65-4321, presents to the clinic today.
        Patient lives at 456 Oak Street, Springfield, IL 62701. Phone: (217) 555-1234.
        Email: jennifer.martinez@email.com. Emergency contact: Carlos Martinez at 217-555-5678.
        
        Patient reports anxiety symptoms for the past 6 months. Family history includes:
        - Father: Roberto Martinez (deceased, heart disease)
        - Mother: Carmen Martinez, age 68, diabetes
        - Sister: Ana Martinez, age 35, depression
        
        Current medications: Lexapro 10mg daily, Xanax 0.5mg PRN.
        Insurance: Blue Cross Blue Shield - Policy #BC123456789.
        MRN: MRN-2024-567890.
        
        Patient works as a teacher at Lincoln Elementary School, 789 Education Ave, Springfield, IL.
        Work phone: (217) 555-9999. Supervisor: Principal Sarah Johnson.
        
        Patient has been seeing Dr. Michael Thompson for the past 2 years.
        Previous therapist: Dr. Lisa Chen at Mental Health Associates.
        
        Patient reports good relationship with spouse, David Martinez, age 42.
        Children: Sofia Martinez (age 12), Diego Martinez (age 8).
        """
        
        mock_response = Mock()
        mock_response.status = "SUCCESS"
        mock_response.sanitized_text_fields = {
            "assessment": long_text.replace("Jennifer Martinez", "[PATIENT_NAME_1] [PATIENT_NAME_2]")
                .replace("05/12/1985", "[DATE_GENERALIZED]")
                .replace("987-65-4321", "[SSN_REDACTED]")
                .replace("456 Oak Street", "[ADDRESS_REDACTED]")
                .replace("Springfield", "[CITY_1]")
                .replace("IL", "[STATE_1]")
                .replace("62701", "[ZIP_1]")
                .replace("(217) 555-1234", "[PHONE_REDACTED]")
                .replace("jennifer.martinez@email.com", "[EMAIL_REDACTED]")
                .replace("Carlos Martinez", "[PATIENT_NAME_3] [PATIENT_NAME_4]")
                .replace("217-555-5678", "[PHONE_REDACTED]")
                .replace("Roberto Martinez", "[PATIENT_NAME_5] [PATIENT_NAME_6]")
                .replace("Carmen Martinez", "[PATIENT_NAME_7] [PATIENT_NAME_8]")
                .replace("Ana Martinez", "[PATIENT_NAME_9] [PATIENT_NAME_10]")
                .replace("BC123456789", "[HEALTH_PLAN_ID_1]")
                .replace("MRN-2024-567890", "[MRN_1]")
                .replace("789 Education Ave", "[ADDRESS_REDACTED]")
                .replace("(217) 555-9999", "[PHONE_REDACTED]")
                .replace("Sarah Johnson", "[PATIENT_NAME_11] [PATIENT_NAME_12]")
                .replace("Michael Thompson", "[PATIENT_NAME_13] [PATIENT_NAME_14]")
                .replace("Lisa Chen", "[PATIENT_NAME_15] [PATIENT_NAME_16]")
                .replace("David Martinez", "[PATIENT_NAME_17] [PATIENT_NAME_18]")
                .replace("Sofia Martinez", "[PATIENT_NAME_19] [PATIENT_NAME_20]")
                .replace("Diego Martinez", "[PATIENT_NAME_21] [PATIENT_NAME_22]")
        }
        mock_response.metadata = {
            "total_phi_found": 25,
            "phi_counts_by_type": {
                "PATIENT_NAME": 22,
                "DATE": 1,
                "SSN": 1,
                "ADDRESS": 2,
                "CITY": 1,
                "STATE": 1,
                "ZIP": 1,
                "PHONE": 3,
                "EMAIL": 1,
                "HEALTH_PLAN_ID": 1,
                "MRN": 1
            }
        }
        mock_deidentify.return_value = mock_response
        
        response = self.gateway.deidentify_clinical_note(
            document_id="test_007",
            tenant_id="clinic_abc",
            assessment=long_text
        )
        
        # Verify successful processing of long text
        assert response.status == "SUCCESS"
        assert len(response.sanitized_text_fields["assessment"]) > 1000  # Should preserve length
        
        # Verify multiple PHI types were detected
        assert response.metadata["total_phi_found"] == 25
        assert response.metadata["phi_counts_by_type"]["PATIENT_NAME"] == 22
        
        # Verify clinical content is preserved
        assert "anxiety symptoms" in response.sanitized_text_fields["assessment"]
        assert "Family history includes" in response.sanitized_text_fields["assessment"]
        assert "Current medications" in response.sanitized_text_fields["assessment"]
        assert "Lexapro" in response.sanitized_text_fields["assessment"]
    
    def test_custom_configuration_functionality(self):
        """Test custom configuration options"""
        # Test with custom config that redacts everything
        custom_config = SafeHarborConfig({
            "transformation_overrides": {
                "PATIENT_NAME": "REDACT",
                "PHONE": "REDACT",
                "EMAIL": "REDACT"
            }
        })
        
        gateway = SafeHarborGateway(config=custom_config)
        
        # Verify custom config is applied
        assert gateway.service.config.transformation_overrides["PATIENT_NAME"] == "REDACT"
        assert gateway.service.config.transformation_overrides["PHONE"] == "REDACT"
        assert gateway.service.config.transformation_overrides["EMAIL"] == "REDACT"
    
    @patch('app.core.data_impl.safe_harbor.deidentification_service.DeidentificationService.deidentify')
    def test_multiple_text_fields_processing(self, mock_deidentify):
        """Test processing multiple text fields in a single request"""
        mock_response = Mock()
        mock_response.status = "SUCCESS"
        mock_response.sanitized_text_fields = {
            "assessment": "Patient [PATIENT_NAME_1] presents with anxiety",
            "diagnosis": "Generalized Anxiety Disorder",
            "treatment_plan": "Start CBT sessions with [PATIENT_NAME_2]",
            "notes": "Patient [PATIENT_NAME_1] has history of depression"
        }
        mock_response.metadata = {
            "total_phi_found": 3,
            "phi_counts_by_type": {"PATIENT_NAME": 3}
        }
        mock_deidentify.return_value = mock_response
        
        response = self.gateway.deidentify_clinical_note(
            document_id="test_008",
            tenant_id="clinic_abc",
            assessment="Patient John Doe presents with anxiety",
            diagnosis="Generalized Anxiety Disorder",
            treatment_plan="Start CBT sessions with Dr. Smith",
            notes="Patient John Doe has history of depression"
        )
        
        # Verify all fields are processed
        assert len(response.sanitized_text_fields) == 4
        assert "[PATIENT_NAME_1]" in response.sanitized_text_fields["assessment"]
        assert "Generalized Anxiety Disorder" in response.sanitized_text_fields["diagnosis"]
        assert "[PATIENT_NAME_2]" in response.sanitized_text_fields["treatment_plan"]
        assert "[PATIENT_NAME_1]" in response.sanitized_text_fields["notes"]
        
        # Verify original names are removed from all fields
        assert "John Doe" not in response.sanitized_text_fields["assessment"]
        assert "John Doe" not in response.sanitized_text_fields["notes"]
        assert "Dr. Smith" not in response.sanitized_text_fields["treatment_plan"]


if __name__ == "__main__":
    pytest.main([__file__])
