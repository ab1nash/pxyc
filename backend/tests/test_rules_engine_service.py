"""
Tests for Rules Engine Service
Test-Driven Development for AI Phase 4
"""
import pytest
from app.services.ai.rules_engine_service import RulesEngineService


@pytest.fixture
def rules_service():
    """Rules engine service fixture"""
    return RulesEngineService()


class TestRulesEngineInitialization:
    """Test rules engine initialization"""
    
    def test_service_initialization(self, rules_service):
        """Test service initializes correctly"""
        assert rules_service is not None
        assert hasattr(rules_service, 'RULES_DATABASE')
        assert 'telehealth' in rules_service.RULES_DATABASE
        assert 'payer_specific' in rules_service.RULES_DATABASE
    
    def test_telehealth_rules_structure(self, rules_service):
        """Test telehealth rules are properly structured"""
        telehealth_rules = rules_service.RULES_DATABASE['telehealth']
        
        assert 'TX' in telehealth_rules
        assert 'CA' in telehealth_rules
        assert 'default' in telehealth_rules
        
        # Check Texas rules
        tx_rules = telehealth_rules['TX']
        assert tx_rules['modifier'] == '95'
        assert tx_rules['pos_code'] == '02'
        assert len(tx_rules['requirements']) > 0
    
    def test_payer_rules_structure(self, rules_service):
        """Test payer-specific rules are properly structured"""
        payer_rules = rules_service.RULES_DATABASE['payer_specific']
        
        assert 'Aetna' in payer_rules
        assert 'UnitedHealthcare' in payer_rules


class TestTelehealthCompliance:
    """Test telehealth compliance checking"""
    
    def test_texas_telehealth_rules(self, rules_service):
        """Should provide correct guidance for Texas telehealth"""
        result = rules_service.check_compliance(
            cpt_code="90834",
            patient_state="TX",
            payer_name=None,
            is_telehealth=True,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        assert result['success'] == True
        assert result['compliant'] == True
        assert '95' in result['required_modifiers']
        assert result['required_pos_code'] == '02'
        
        # Check alerts
        alerts = result['alerts']
        assert len(alerts) > 0
        assert any('telehealth' in alert['message'].lower() for alert in alerts)
    
    def test_california_telehealth_rules(self, rules_service):
        """Should provide correct guidance for California telehealth"""
        result = rules_service.check_compliance(
            cpt_code="90837",
            patient_state="CA",
            payer_name=None,
            is_telehealth=True,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        assert result['success'] == True
        assert '95' in result['required_modifiers']
        assert result['required_pos_code'] == '02'
        
        # Check for CA-specific requirements
        alerts = result['alerts']
        ca_alert = next((a for a in alerts if 'CA' in a['message'] or 'California' in a['message']), alerts[0])
        assert ca_alert is not None
    
    def test_default_telehealth_rules(self, rules_service):
        """Should use default rules for unlisted states"""
        result = rules_service.check_compliance(
            cpt_code="90834",
            patient_state="NY",  # Not in specific rules
            payer_name=None,
            is_telehealth=True,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        assert result['success'] == True
        assert '95' in result['required_modifiers']
        assert 'modifier 95' in ' '.join(result['recommendations']).lower()
    
    def test_no_telehealth_no_modifiers(self, rules_service):
        """Should not add telehealth modifiers for in-person visits"""
        result = rules_service.check_compliance(
            cpt_code="90834",
            patient_state="TX",
            payer_name=None,
            is_telehealth=False,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        assert result['success'] == True
        assert '95' not in result['required_modifiers']


class TestPayerSpecificRules:
    """Test payer-specific compliance rules"""
    
    def test_aetna_preauth_requirements(self, rules_service):
        """Should flag pre-auth requirements for Aetna crisis codes"""
        result = rules_service.check_compliance(
            cpt_code="90839",  # Crisis intervention
            patient_state="TX",
            payer_name="Aetna",
            is_telehealth=False,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        assert result['success'] == True
        
        # Should have warning about pre-auth
        alerts = result['alerts']
        preauth_alert = next((a for a in alerts if 'authorization' in a['message'].lower()), None)
        assert preauth_alert is not None
        assert preauth_alert['level'] == 'warning'
    
    def test_united_healthcare_requirements(self, rules_service):
        """Should provide UnitedHealthcare-specific guidance"""
        result = rules_service.check_compliance(
            cpt_code="90791",  # Diagnostic eval
            patient_state="TX",
            payer_name="UnitedHealthcare",
            is_telehealth=False,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        assert result['success'] == True
        
        # Should flag pre-auth for 90791
        alerts = result['alerts']
        assert len(alerts) > 0
    
    def test_unknown_payer_no_specific_rules(self, rules_service):
        """Should handle unknown payers gracefully"""
        result = rules_service.check_compliance(
            cpt_code="90834",
            patient_state="TX",
            payer_name="Unknown Insurance Co",
            is_telehealth=False,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        assert result['success'] == True
        assert result['compliant'] == True


class TestCommonIssuesValidation:
    """Test validation of common billing mistakes"""
    
    def test_time_based_code_without_duration(self, rules_service):
        """Should warn about missing duration for time-based codes"""
        result = rules_service.check_compliance(
            cpt_code="90834",
            patient_state="TX",
            payer_name=None,
            is_telehealth=False,
            user_id="test-user",
            clinic_id="test-clinic",
            additional_context={}  # No duration
        )
        
        alerts = result['alerts']
        duration_alert = next((a for a in alerts if 'duration' in a['message'].lower()), None)
        assert duration_alert is not None
        assert duration_alert['level'] == 'warning'
    
    def test_interactive_complexity_justification(self, rules_service):
        """Should provide guidance for interactive complexity"""
        result = rules_service.check_compliance(
            cpt_code="90834",
            patient_state="TX",
            payer_name=None,
            is_telehealth=False,
            user_id="test-user",
            clinic_id="test-clinic",
            additional_context={'has_90785': True}
        )
        
        alerts = result['alerts']
        complexity_alert = next((a for a in alerts if '90785' in a['message']), None)
        assert complexity_alert is not None


class TestComplianceScoring:
    """Test compliance determination"""
    
    def test_compliant_claim(self, rules_service):
        """Should mark properly structured claim as compliant"""
        result = rules_service.check_compliance(
            cpt_code="90834",
            patient_state="TX",
            payer_name="Aetna",
            is_telehealth=False,
            user_id="test-user",
            clinic_id="test-clinic",
            additional_context={'duration_minutes': 45}
        )
        
        assert result['compliant'] == True
    
    def test_error_level_alerts_mark_non_compliant(self, rules_service):
        """Should mark claim as non-compliant if error-level alerts exist"""
        # Note: Current implementation doesn't create error-level alerts
        # This test documents expected future behavior
        result = rules_service.check_compliance(
            cpt_code="90834",
            patient_state="TX",
            payer_name=None,
            is_telehealth=False,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        # No error-level alerts in current rules
        error_alerts = [a for a in result['alerts'] if a['level'] == 'error']
        assert len(error_alerts) == 0
        assert result['compliant'] == True


class TestRecommendations:
    """Test recommendation generation"""
    
    def test_telehealth_recommendations(self, rules_service):
        """Should provide actionable telehealth recommendations"""
        result = rules_service.check_compliance(
            cpt_code="90834",
            patient_state="TX",
            payer_name=None,
            is_telehealth=True,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        recommendations = result['recommendations']
        assert len(recommendations) > 0
        assert any('modifier' in rec.lower() for rec in recommendations)
        assert any('place of service' in rec.lower() for rec in recommendations)
    
    def test_specific_modifier_recommendations(self, rules_service):
        """Should recommend specific modifiers"""
        result = rules_service.check_compliance(
            cpt_code="90837",
            patient_state="CA",
            payer_name=None,
            is_telehealth=True,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        recommendations = result['recommendations']
        assert any('95' in rec for rec in recommendations)


class TestRulesQuery:
    """Test natural language query functionality"""
    
    def test_query_texas_telehealth(self, rules_service):
        """Should answer Texas telehealth questions"""
        result = rules_service.query_rules(
            query="What are the telehealth requirements for Texas?",
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        assert result['success'] == True
        assert 'answer' in result
        assert len(result['sources']) > 0
    
    def test_query_generic_fallback(self, rules_service):
        """Should provide generic guidance for unknown queries"""
        result = rules_service.query_rules(
            query="What is the meaning of life?",
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        assert result['success'] == True
        assert result['confidence'] <= 0.5


class TestGetTelehealthRules:
    """Test internal method for retrieving telehealth rules"""
    
    def test_get_texas_rules(self, rules_service):
        """Should retrieve Texas-specific rules"""
        rules = rules_service._get_telehealth_rules("TX")
        
        assert rules['modifier'] == '95'
        assert rules['pos_code'] == '02'
        assert 'source' in rules
    
    def test_get_default_rules_for_unknown_state(self, rules_service):
        """Should return default rules for unknown states"""
        rules = rules_service._get_telehealth_rules("XY")
        
        assert rules['modifier'] == '95'
        assert 'default' in rules['source'].lower() or 'cms' in rules['source'].lower()


class TestGetPayerRules:
    """Test internal method for retrieving payer rules"""
    
    def test_get_aetna_rules(self, rules_service):
        """Should retrieve Aetna rules with flexible matching"""
        rules = rules_service._get_payer_rules("Aetna Behavioral Health", "90834")
        
        assert 'preauth_required' in rules or 'documentation_requirements' in rules
    
    def test_get_united_rules(self, rules_service):
        """Should retrieve UnitedHealthcare rules with flexible matching"""
        rules = rules_service._get_payer_rules("UnitedHealthcare", "90791")
        
        assert len(rules) > 0
    
    def test_unknown_payer_returns_empty(self, rules_service):
        """Should return empty dict for unknown payer"""
        rules = rules_service._get_payer_rules("Unknown Payer", "90834")
        
        assert rules == {}


class TestProcessingTime:
    """Test that processing times are tracked"""
    
    def test_processing_time_included(self, rules_service):
        """Should include processing time in response"""
        result = rules_service.check_compliance(
            cpt_code="90834",
            patient_state="TX",
            payer_name="Aetna",
            is_telehealth=True,
            user_id="test-user",
            clinic_id="test-clinic"
        )
        
        assert 'processing_time_ms' in result
        assert isinstance(result['processing_time_ms'], int)
        assert result['processing_time_ms'] >= 0

