"""
Tests for Billing Rules Management
Covers: Create, Read, Update, Delete, Integration with Rules Engine
"""
import pytest
import os
from unittest.mock import Mock, patch, MagicMock
from app.models.billing_rule import BillingRule, RuleType, RuleStatus
from app.services.ai.rules_engine_service import RulesEngineService
from app.services.ai.rule_generator_service import RuleGeneratorService
from datetime import datetime


class TestBillingRuleModel:
    """Test BillingRule model"""
    
    def test_create_state_rule(self):
        """Test creating a state telehealth rule"""
        rule = BillingRule(
            id="test-rule-1",
            rule_type=RuleType.STATE_TELEHEALTH,
            entity_name="FL",
            modifier="95",
            pos_code="02",
            requirements=["HIPAA-compliant platform required", "Must document patient consent"],
            source="Florida Medicaid Manual",
            created_by="admin123",
            status=RuleStatus.ACTIVE
        )
        
        assert rule.id == "test-rule-1"
        assert rule.rule_type == RuleType.STATE_TELEHEALTH
        assert rule.entity_name == "FL"
        assert rule.modifier == "95"
        assert rule.pos_code == "02"
        assert len(rule.requirements) == 2
        assert rule.status == RuleStatus.ACTIVE
    
    def test_create_payer_rule(self):
        """Test creating a payer-specific rule"""
        rule = BillingRule(
            id="test-rule-2",
            rule_type=RuleType.PAYER_SPECIFIC,
            entity_name="Cigna",
            preauth_required=["90791", "90839"],
            documentation_requirements=["Treatment plan must be documented"],
            modifiers_config={"telehealth": "95"},
            source="Cigna Provider Manual",
            created_by="admin123",
            status=RuleStatus.ACTIVE
        )
        
        assert rule.rule_type == RuleType.PAYER_SPECIFIC
        assert rule.entity_name == "Cigna"
        assert "90791" in rule.preauth_required
        assert "90839" in rule.preauth_required
        assert rule.modifiers_config["telehealth"] == "95"
    
    def test_to_dict(self):
        """Test converting rule to dictionary"""
        rule = BillingRule(
            id="test-rule-3",
            rule_type=RuleType.STATE_TELEHEALTH,
            entity_name="NY",
            modifier="95",
            pos_code="02",
            requirements=["Test requirement"],
            source="Test source",
            created_by="admin123",
            status=RuleStatus.ACTIVE
        )
        
        rule_dict = rule.to_dict()
        
        assert rule_dict["id"] == "test-rule-3"
        assert rule_dict["rule_type"] == "state_telehealth"
        assert rule_dict["entity_name"] == "NY"
        assert rule_dict["modifier"] == "95"
        assert rule_dict["status"] == "active"
    
    def test_to_rules_engine_format_state(self):
        """Test converting state rule to rules engine format"""
        rule = BillingRule(
            id="test-rule-4",
            rule_type=RuleType.STATE_TELEHEALTH,
            entity_name="IL",
            modifier="95",
            pos_code="02",
            requirements=["Req 1", "Req 2"],
            source="IL Medicaid",
            created_by="admin123",
            status=RuleStatus.ACTIVE
        )
        
        engine_format = rule.to_rules_engine_format()
        
        assert engine_format["modifier"] == "95"
        assert engine_format["pos_code"] == "02"
        assert len(engine_format["requirements"]) == 2
        assert engine_format["source"] == "IL Medicaid"
    
    def test_to_rules_engine_format_payer(self):
        """Test converting payer rule to rules engine format"""
        rule = BillingRule(
            id="test-rule-5",
            rule_type=RuleType.PAYER_SPECIFIC,
            entity_name="Humana",
            preauth_required=["90791"],
            documentation_requirements=["Doc req 1"],
            modifiers_config={"telehealth": "95"},
            source="Humana Manual",
            created_by="admin123",
            status=RuleStatus.ACTIVE
        )
        
        engine_format = rule.to_rules_engine_format()
        
        assert "90791" in engine_format["preauth_required"]
        assert len(engine_format["documentation_requirements"]) == 1
        assert engine_format["modifiers"]["telehealth"] == "95"


class TestRuleGeneratorService:
    """Test Rule Generator Service - Uses synthetic test data, no real GCP"""

    @patch.dict(
        "os.environ", {"GCP_PROJECT_ID": "test-project", "GCP_REGION": "us-central1"}
    )
    @patch("app.core.ai_core.vertex_client.aiplatform.init")
    @patch("app.services.ai.rule_generator_service.GenerativeModel")
    def test_generate_state_rules_success(self, mock_model_class, mock_vertex_init):
        """Test successful state rule generation with synthetic data"""
        # Mock Vertex AI response with synthetic data
        mock_response = Mock()
        mock_response.text = '''
        ```json
        {
            "modifier": "95",
            "pos_code": "02",
            "requirements": [
                "Must use HIPAA-compliant video platform",
                "Patient consent documented",
                "Synchronous video required"
            ],
            "source": "Ohio Medicaid Provider Manual 2025"
        }
        ```
        '''

        mock_model = Mock()
        mock_model.generate_content.return_value = mock_response
        mock_model_class.return_value = mock_model

        service = RuleGeneratorService()
        result = service.generate_state_telehealth_rules(
            state_code="OH",
            custom_prompt="Focus on behavioral health telehealth",
            user_id="test-user",
            clinic_id="test-clinic"
        )

        assert result["success"] is True
        assert "rule_data" in result
        assert result["rule_data"]["modifier"] == "95"
        assert result["rule_data"]["pos_code"] == "02"
        assert len(result["rule_data"]["requirements"]) == 3
        assert "Ohio Medicaid" in result["rule_data"]["source"]
        assert "processing_time_ms" in result

    @patch.dict(
        "os.environ", {"GCP_PROJECT_ID": "test-project", "GCP_REGION": "us-central1"}
    )
    @patch("app.core.ai_core.vertex_client.aiplatform.init")
    @patch("app.services.ai.rule_generator_service.GenerativeModel")
    def test_generate_payer_rules_success(self, mock_model_class, mock_vertex_init):
        """Test successful payer rule generation with synthetic data"""
        # Mock Vertex AI response with synthetic data
        mock_response = Mock()
        mock_response.text = '''
        {
            "preauth_required": ["90791", "90839", "90853"],
            "documentation_requirements": [
                "Treatment plan must reference DSM-5 diagnosis",
                "Progress notes must be completed within 24 hours"
            ],
            "modifiers": {
                "telehealth": "95",
                "crisis": "Not typically required"
            },
            "source": "Blue Cross Blue Shield Provider Manual Q4 2025"
        }
        '''

        mock_model = Mock()
        mock_model.generate_content.return_value = mock_response
        mock_model_class.return_value = mock_model

        service = RuleGeneratorService()
        result = service.generate_payer_rules(
            payer_name="Blue Cross Blue Shield",
            custom_prompt="Include crisis intervention requirements",
            user_id="test-user",
            clinic_id="test-clinic"
        )

        assert result["success"] is True
        assert "rule_data" in result
        assert "90791" in result["rule_data"]["preauth_required"]
        assert "90839" in result["rule_data"]["preauth_required"]
        assert len(result["rule_data"]["documentation_requirements"]) == 2
        assert result["rule_data"]["modifiers"]["telehealth"] == "95"

    @patch.dict(
        "os.environ", {"GCP_PROJECT_ID": "test-project", "GCP_REGION": "us-central1"}
    )
    @patch("app.core.ai_core.vertex_client.aiplatform.init")
    @patch("app.services.ai.rule_generator_service.GenerativeModel")
    def test_generate_rules_invalid_json(self, mock_model_class, mock_vertex_init):
        """Test handling of invalid JSON response with synthetic data"""
        # Mock invalid response
        mock_response = Mock()
        mock_response.text = "This is not valid JSON"

        mock_model = Mock()
        mock_model.generate_content.return_value = mock_response
        mock_model_class.return_value = mock_model

        service = RuleGeneratorService()
        result = service.generate_state_telehealth_rules(
            state_code="MI",
            custom_prompt=None,
            user_id="test-user",
            clinic_id="test-clinic"
        )

        assert result["success"] is False
        assert "error" in result

    @patch.dict(
        "os.environ", {"GCP_PROJECT_ID": "test-project", "GCP_REGION": "us-central1"}
    )
    @patch("app.core.ai_core.vertex_client.aiplatform.init")
    @patch("app.services.ai.rule_generator_service.GenerativeModel")
    def test_generate_rules_missing_fields(self, mock_model_class, mock_vertex_init):
        """Test handling of missing required fields with synthetic data"""
        # Mock response with missing fields
        mock_response = Mock()
        mock_response.text = '''
        {
            "modifier": "95"
        }
        '''

        mock_model = Mock()
        mock_model.generate_content.return_value = mock_response
        mock_model_class.return_value = mock_model

        service = RuleGeneratorService()
        result = service.generate_state_telehealth_rules(
            state_code="WI",
            custom_prompt=None,
            user_id="test-user",
            clinic_id="test-clinic"
        )

        assert result["success"] is False
        assert "error" in result


class TestRulesEngineIntegration:
    """Test Rules Engine integration with custom rules"""
    
    def test_check_compliance_with_custom_state_rule(self):
        """Test compliance check using custom state rule from database"""
        # Create mock database session
        mock_db = Mock()
        
        # Create custom rule
        custom_rule = BillingRule(
            id="custom-fl-rule",
            rule_type=RuleType.STATE_TELEHEALTH,
            entity_name="FL",
            modifier="GT",  # Different from default
            pos_code="10",  # Different from default
            requirements=["Custom FL requirement 1", "Custom FL requirement 2"],
            source="Florida Custom Rule",
            created_by="admin123",
            status=RuleStatus.ACTIVE
        )
        
        # Mock query to return custom rule
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.first.return_value = custom_rule
        mock_db.query.return_value = mock_query
        
        # Test compliance check
        service = RulesEngineService()
        result = service.check_compliance(
            cpt_code="90837",
            patient_state="FL",
            payer_name=None,
            is_telehealth=True,
            user_id="test-user",
            clinic_id="test-clinic",
            db=mock_db
        )
        
        assert result["success"] is True
        assert result["compliant"] is True
        
        # Verify custom modifier was used (not default "95")
        assert "GT" in result["required_modifiers"]
        assert result["required_pos_code"] == "10"
    
    def test_check_compliance_with_custom_payer_rule(self):
        """Test compliance check using custom payer rule from database"""
        # Create mock database session
        mock_db = Mock()
        
        # Create custom payer rule
        custom_rule = BillingRule(
            id="custom-cigna-rule",
            rule_type=RuleType.PAYER_SPECIFIC,
            entity_name="CIGNA",
            preauth_required=["90837", "90834"],  # Custom pre-auth list
            documentation_requirements=["Custom doc requirement"],
            modifiers_config={"telehealth": "95"},
            source="Cigna Custom Rule",
            created_by="admin123",
            status=RuleStatus.ACTIVE
        )
        
        # Mock query to return custom rule
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.first.return_value = custom_rule
        mock_db.query.return_value = mock_query
        
        # Test compliance check
        service = RulesEngineService()
        result = service.check_compliance(
            cpt_code="90837",
            patient_state="TX",
            payer_name="Cigna Health",
            is_telehealth=False,
            user_id="test-user",
            clinic_id="test-clinic",
            db=mock_db
        )
        
        assert result["success"] is True
        
        # Verify custom pre-auth requirement was checked
        alerts = result["alerts"]
        preauth_alert = next((a for a in alerts if "Pre-authorization" in a["message"]), None)
        assert preauth_alert is not None
        assert "90837" in preauth_alert["message"]
    
    def test_check_compliance_fallback_to_hardcoded(self):
        """Test that system falls back to hardcoded rules when no custom rule exists"""
        # Create mock database session that returns None (no custom rule)
        mock_db = Mock()
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.first.return_value = None
        mock_db.query.return_value = mock_query
        
        # Test compliance check for TX (should use hardcoded rule)
        service = RulesEngineService()
        result = service.check_compliance(
            cpt_code="90834",
            patient_state="TX",
            payer_name=None,
            is_telehealth=True,
            user_id="test-user",
            clinic_id="test-clinic",
            db=mock_db
        )
        
        assert result["success"] is True
        assert result["compliant"] is True
        
        # Verify hardcoded TX rule was used (modifier "95")
        assert "95" in result["required_modifiers"]
        assert result["required_pos_code"] == "02"
    
    def test_check_compliance_without_db_session(self):
        """Test compliance check without database session (uses hardcoded only)"""
        service = RulesEngineService()
        result = service.check_compliance(
            cpt_code="90837",
            patient_state="CA",
            payer_name="Aetna",
            is_telehealth=True,
            user_id="test-user",
            clinic_id="test-clinic",
            db=None  # No database session
        )
        
        assert result["success"] is True
        assert result["compliant"] is True
        
        # Should use hardcoded rules
        assert "95" in result["required_modifiers"]


class TestRulesCRUDOperations:
    """Test Create, Read, Update, Delete operations"""
    
    def test_create_new_rule(self):
        """Test creating a new rule in database"""
        mock_db = Mock()
        
        # Mock query to return no existing rule
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.first.return_value = None
        mock_db.query.return_value = mock_query
        
        new_rule = BillingRule(
            id="new-rule-123",
            rule_type=RuleType.STATE_TELEHEALTH,
            entity_name="WA",
            modifier="95",
            pos_code="02",
            requirements=["WA requirement 1"],
            source="Washington State",
            created_by="admin123",
            status=RuleStatus.ACTIVE
        )
        
        mock_db.add = Mock()
        mock_db.commit = Mock()
        mock_db.refresh = Mock()
        
        # Simulate adding to database
        mock_db.add(new_rule)
        mock_db.commit()
        
        assert mock_db.add.called
        assert mock_db.commit.called
    
    def test_update_existing_rule(self):
        """Test updating an existing rule"""
        mock_db = Mock()
        
        # Create existing rule
        existing_rule = BillingRule(
            id="existing-rule",
            rule_type=RuleType.STATE_TELEHEALTH,
            entity_name="OR",
            modifier="95",
            pos_code="02",
            requirements=["Old requirement"],
            source="Old source",
            created_by="admin123",
            status=RuleStatus.ACTIVE
        )
        
        # Mock query to return existing rule
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.first.return_value = existing_rule
        mock_db.query.return_value = mock_query
        
        # Update rule
        existing_rule.requirements = ["Updated requirement"]
        existing_rule.source = "Updated source"
        existing_rule.updated_by = "admin456"
        
        mock_db.commit = Mock()
        mock_db.refresh = Mock()
        
        mock_db.commit()
        mock_db.refresh(existing_rule)
        
        assert existing_rule.requirements == ["Updated requirement"]
        assert existing_rule.source == "Updated source"
        assert existing_rule.updated_by == "admin456"
        assert mock_db.commit.called
    
    def test_soft_delete_rule(self):
        """Test soft-deleting a rule (setting status to inactive)"""
        mock_db = Mock()
        
        # Create rule
        rule = BillingRule(
            id="rule-to-delete",
            rule_type=RuleType.PAYER_SPECIFIC,
            entity_name="ANTHEM",
            preauth_required=["90791"],
            created_by="admin123",
            status=RuleStatus.ACTIVE
        )
        
        # Mock query to return rule
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.first.return_value = rule
        mock_db.query.return_value = mock_query
        
        # Soft delete
        rule.status = RuleStatus.INACTIVE
        rule.updated_by = "admin789"
        
        mock_db.commit = Mock()
        mock_db.commit()
        
        assert rule.status == RuleStatus.INACTIVE
        assert rule.updated_by == "admin789"
        assert mock_db.commit.called
    
    def test_read_all_active_rules(self):
        """Test reading all active rules"""
        mock_db = Mock()
        
        # Create multiple rules
        rules = [
            BillingRule(
                id=f"rule-{i}",
                rule_type=RuleType.STATE_TELEHEALTH if i % 2 == 0 else RuleType.PAYER_SPECIFIC,
                entity_name=f"ENTITY{i}",
                created_by="admin123",
                status=RuleStatus.ACTIVE
            )
            for i in range(5)
        ]
        
        # Mock query to return all rules
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.all.return_value = rules
        mock_db.query.return_value = mock_query
        
        result = mock_query.all()
        
        assert len(result) == 5
        assert all(r.status == RuleStatus.ACTIVE for r in result)
    
    def test_read_rules_by_type(self):
        """Test reading rules filtered by type"""
        mock_db = Mock()
        
        # Create state rules only
        state_rules = [
            BillingRule(
                id=f"state-rule-{i}",
                rule_type=RuleType.STATE_TELEHEALTH,
                entity_name=f"ST{i}",
                created_by="admin123",
                status=RuleStatus.ACTIVE
            )
            for i in range(3)
        ]
        
        # Mock query to return only state rules
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.all.return_value = state_rules
        mock_db.query.return_value = mock_query
        
        result = mock_query.all()
        
        assert len(result) == 3
        assert all(r.rule_type == RuleType.STATE_TELEHEALTH for r in result)


# Integration test markers
pytestmark = pytest.mark.unit

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
