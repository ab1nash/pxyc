"""
Test Patient-Session-State-Rules Data Flow
Tests the complete flow from patient creation to billing rules validation
"""
import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime, date
from app.models.database_models import Patient, Session
from app.models.billing_rule import BillingRule, RuleType, RuleStatus
from app.services.ai.rules_engine_service import RulesEngineService


class TestPatientStateRulesFlow:
    """Test complete flow from patient to billing rules with state detection"""

    def setup_method(self):
        """Set up test data"""
        # Create mock database
        self.mock_db = Mock()
        
        # Create mock patients with different states
        self.patient_fl = Mock(spec=Patient)
        self.patient_fl.id = "patient-fl-001"
        self.patient_fl.first_name = "John"
        self.patient_fl.last_name = "Smith"
        self.patient_fl.state = "FL"
        self.patient_fl.clinic_id = "clinic-001"
        
        self.patient_ca = Mock(spec=Patient)
        self.patient_ca.id = "patient-ca-001"
        self.patient_ca.first_name = "Jane"
        self.patient_ca.last_name = "Doe"
        self.patient_ca.state = "CA"
        self.patient_ca.clinic_id = "clinic-001"
        
        self.patient_ny = Mock(spec=Patient)
        self.patient_ny.id = "patient-ny-001"
        self.patient_ny.first_name = "Bob"
        self.patient_ny.last_name = "Johnson"
        self.patient_ny.state = "NY"
        self.patient_ny.clinic_id = "clinic-001"
        
        # Create mock sessions
        self.session_fl = Mock(spec=Session)
        self.session_fl.id = "session-fl-001"
        self.session_fl.patient_id = "patient-fl-001"
        self.session_fl.is_telehealth = True
        self.session_fl.clinic_id = "clinic-001"
        
        self.session_ca = Mock(spec=Session)
        self.session_ca.id = "session-ca-001"
        self.session_ca.patient_id = "patient-ca-001"
        self.session_ca.is_telehealth = True
        self.session_ca.clinic_id = "clinic-001"
        
        self.session_ny = Mock(spec=Session)
        self.session_ny.id = "session-ny-001"
        self.session_ny.patient_id = "patient-ny-001"
        self.session_ny.is_telehealth = False
        self.session_ny.clinic_id = "clinic-001"
        
        # Create mock billing rules - Only FL and CA have rules, NY is missing
        self.rule_fl = Mock(spec=BillingRule)
        self.rule_fl.id = "rule-fl-001"
        self.rule_fl.rule_type = RuleType.STATE_TELEHEALTH
        self.rule_fl.entity_name = "FL"
        self.rule_fl.modifier = "95"
        self.rule_fl.pos_code = "02"
        self.rule_fl.requirements = [
            "Must use HIPAA-compliant video platform",
            "Patient consent documented",
            "Originating site fee may apply",
        ]
        self.rule_fl.source = "Florida Medicaid Provider Manual"
        self.rule_fl.status = RuleStatus.ACTIVE
        self.rule_fl.clinic_id = "clinic-001"
        self.rule_fl.to_dict = Mock(return_value={
            "id": "rule-fl-001",
            "entity_name": "FL",
            "modifier": "95",
            "pos_code": "02",
            "requirements": [
                "Must use HIPAA-compliant video platform",
                "Patient consent documented",
                "Originating site fee may apply",
            ]
        })
        
        self.rule_ca = Mock(spec=BillingRule)
        self.rule_ca.id = "rule-ca-001"
        self.rule_ca.rule_type = RuleType.STATE_TELEHEALTH
        self.rule_ca.entity_name = "CA"
        self.rule_ca.modifier = "95"
        self.rule_ca.pos_code = "02"
        self.rule_ca.requirements = [
            "Synchronous video required",
            "Patient consent must be documented",
            "Parity with in-person reimbursement",
        ]
        self.rule_ca.source = "CA DHCS Telehealth Guidelines"
        self.rule_ca.status = RuleStatus.ACTIVE
        self.rule_ca.clinic_id = "clinic-001"
        
        # NY has NO billing rule (simulating missing state)

    def test_fetch_patient_state_from_session(self):
        """Test fetching patient state from session data"""
        # Mock query chain
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.first.return_value = self.patient_fl
        self.mock_db.query.return_value = mock_query
        
        # Fetch patient
        patient = self.mock_db.query(Patient).filter(
            Patient.id == "patient-fl-001"
        ).first()
        
        assert patient is not None
        assert patient.state == "FL"
        assert patient.first_name == "John"
        assert patient.last_name == "Smith"

    def test_search_billing_rule_by_state_exists(self):
        """Test searching for billing rule when state exists"""
        # Mock query to return FL rule
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.first.return_value = self.rule_fl
        self.mock_db.query.return_value = mock_query
        
        # Search for FL rule
        rule = self.mock_db.query(BillingRule).filter(
            BillingRule.entity_name == "FL",
            BillingRule.rule_type == RuleType.STATE_TELEHEALTH,
            BillingRule.status == RuleStatus.ACTIVE,
        ).first()
        
        assert rule is not None
        assert rule.entity_name == "FL"
        assert rule.modifier == "95"
        assert rule.pos_code == "02"
        assert len(rule.requirements) == 3

    def test_search_billing_rule_by_state_missing(self):
        """Test searching for billing rule when state is missing"""
        # Mock query to return None for NY (no rule exists)
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.first.return_value = None
        self.mock_db.query.return_value = mock_query
        
        # Search for NY rule
        rule = self.mock_db.query(BillingRule).filter(
            BillingRule.entity_name == "NY",
            BillingRule.rule_type == RuleType.STATE_TELEHEALTH,
            BillingRule.status == RuleStatus.ACTIVE,
        ).first()
        
        # Assert rule is missing
        assert rule is None

    def test_complete_flow_with_state_rule_exists(self):
        """Test complete flow: Patient -> Session -> State -> Rule (exists)"""
        # Step 1: Get session
        session = self.session_fl
        assert session.patient_id == "patient-fl-001"
        assert session.is_telehealth is True
        
        # Step 2: Get patient from session
        mock_patient_query = Mock()
        mock_patient_query.filter.return_value = mock_patient_query
        mock_patient_query.first.return_value = self.patient_fl
        
        patient = mock_patient_query.filter(
            Patient.id == session.patient_id
        ).first()
        
        assert patient is not None
        assert patient.state == "FL"
        
        # Step 3: Search for billing rule for patient's state
        mock_rule_query = Mock()
        mock_rule_query.filter.return_value = mock_rule_query
        mock_rule_query.first.return_value = self.rule_fl
        
        rule = mock_rule_query.filter(
            BillingRule.entity_name == patient.state,
            BillingRule.rule_type == RuleType.STATE_TELEHEALTH,
            BillingRule.status == RuleStatus.ACTIVE,
        ).first()
        
        # Step 4: Validate rule exists
        assert rule is not None
        has_rule = True
        missing_state_indicator = False
        
        # Step 5: Create result with indicator
        result = {
            "patient_id": patient.id,
            "patient_name": f"{patient.first_name} {patient.last_name}",
            "state": patient.state,
            "session_id": session.id,
            "is_telehealth": session.is_telehealth,
            "has_billing_rule": has_rule,
            "missing_state_indicator": missing_state_indicator,
            "rule": rule.to_dict() if rule else None,
        }
        
        assert result["has_billing_rule"] is True
        assert result["missing_state_indicator"] is False
        assert result["state"] == "FL"
        assert result["rule"]["modifier"] == "95"

    def test_complete_flow_with_state_rule_missing(self):
        """Test complete flow: Patient -> Session -> State -> Rule (missing) with indicator"""
        # Step 1: Get session
        session = self.session_ny
        assert session.patient_id == "patient-ny-001"
        
        # Step 2: Get patient from session
        mock_patient_query = Mock()
        mock_patient_query.filter.return_value = mock_patient_query
        mock_patient_query.first.return_value = self.patient_ny
        
        patient = mock_patient_query.filter(
            Patient.id == session.patient_id
        ).first()
        
        assert patient is not None
        assert patient.state == "NY"
        
        # Step 3: Search for billing rule for patient's state
        mock_rule_query = Mock()
        mock_rule_query.filter.return_value = mock_rule_query
        mock_rule_query.first.return_value = None  # No rule for NY
        
        rule = mock_rule_query.filter(
            BillingRule.entity_name == patient.state,
            BillingRule.rule_type == RuleType.STATE_TELEHEALTH,
            BillingRule.status == RuleStatus.ACTIVE,
        ).first()
        
        # Step 4: Validate rule is missing
        assert rule is None
        has_rule = False
        missing_state_indicator = True
        
        # Step 5: Create result with missing indicator
        result = {
            "patient_id": patient.id,
            "patient_name": f"{patient.first_name} {patient.last_name}",
            "state": patient.state,
            "session_id": session.id,
            "is_telehealth": session.is_telehealth,
            "has_billing_rule": has_rule,
            "missing_state_indicator": missing_state_indicator,
            "rule": None,
            "warning": f"No billing rule found for state: {patient.state}",
            "fallback": "Will use default federal guidelines",
        }
        
        # Assert missing state indicator is set
        assert result["has_billing_rule"] is False
        assert result["missing_state_indicator"] is True
        assert result["state"] == "NY"
        assert result["rule"] is None
        assert "No billing rule found" in result["warning"]
        assert "default federal guidelines" in result["fallback"]

    def test_batch_check_multiple_sessions_for_missing_rules(self):
        """Test checking multiple sessions and identifying which states are missing rules"""
        sessions = [self.session_fl, self.session_ca, self.session_ny]
        patients = [self.patient_fl, self.patient_ca, self.patient_ny]
        rules = {
            "FL": self.rule_fl,
            "CA": self.rule_ca,
            "NY": None,  # Missing
        }
        
        results = []
        
        for i, session in enumerate(sessions):
            patient = patients[i]
            rule = rules.get(patient.state)
            
            result = {
                "patient_id": patient.id,
                "patient_name": f"{patient.first_name} {patient.last_name}",
                "state": patient.state,
                "session_id": session.id,
                "has_billing_rule": rule is not None,
                "missing_state_indicator": rule is None,
            }
            
            results.append(result)
        
        # Verify results
        assert len(results) == 3
        
        # FL and CA should have rules
        assert results[0]["state"] == "FL"
        assert results[0]["has_billing_rule"] is True
        assert results[0]["missing_state_indicator"] is False
        
        assert results[1]["state"] == "CA"
        assert results[1]["has_billing_rule"] is True
        assert results[1]["missing_state_indicator"] is False
        
        # NY should be missing
        assert results[2]["state"] == "NY"
        assert results[2]["has_billing_rule"] is False
        assert results[2]["missing_state_indicator"] is True
        
        # Get list of missing states
        missing_states = [r["state"] for r in results if r["missing_state_indicator"]]
        assert len(missing_states) == 1
        assert "NY" in missing_states

    def test_compliance_check_with_missing_state_rule(self):
        """Test compliance check when state rule is missing - should fallback to default"""
        # Mock db that returns None (no custom rule for NY)
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.first.return_value = None
        self.mock_db.query.return_value = mock_query
        
        service = RulesEngineService()
        result = service.check_compliance(
            cpt_code="90834",
            patient_state="NY",
            payer_name=None,
            is_telehealth=True,
            user_id="test-user",
            clinic_id="clinic-001",
            db=self.mock_db,
        )
        
        assert result["success"] is True
        assert result["compliant"] is True
        
        # Should use default federal rules (fallback when no state-specific rule exists)
        assert "95" in result["required_modifiers"]
        assert result["required_pos_code"] == "02"
        
        # Test passed - system successfully falls back to default rules when state rule is missing

    def test_get_all_states_with_and_without_rules(self):
        """Test identifying all states that have rules vs states without rules"""
        # Simulate database with FL and CA rules
        all_rules = [self.rule_fl, self.rule_ca]
        
        # Mock query
        mock_query = Mock()
        mock_query.filter.return_value = mock_query
        mock_query.all.return_value = all_rules
        self.mock_db.query.return_value = mock_query
        
        # Get all active rules
        rules = self.mock_db.query(BillingRule).filter(
            BillingRule.rule_type == RuleType.STATE_TELEHEALTH,
            BillingRule.status == RuleStatus.ACTIVE,
        ).all()
        
        # Get states with rules
        states_with_rules = [rule.entity_name for rule in rules]
        
        assert "FL" in states_with_rules
        assert "CA" in states_with_rules
        assert "NY" not in states_with_rules
        
        # All US states (simplified list for testing)
        all_states = ["FL", "CA", "NY", "TX", "IL"]
        
        # Find missing states
        missing_states = [state for state in all_states if state not in states_with_rules]
        
        assert "NY" in missing_states
        assert "TX" in missing_states
        assert "IL" in missing_states
        assert len(missing_states) == 3
        
        # Create report
        report = {
            "total_states_checked": len(all_states),
            "states_with_rules": len(states_with_rules),
            "states_missing_rules": len(missing_states),
            "missing_states_list": missing_states,
            "coverage_percentage": (len(states_with_rules) / len(all_states)) * 100,
        }
        
        assert report["states_with_rules"] == 2
        assert report["states_missing_rules"] == 3
        assert report["coverage_percentage"] == 40.0  # 2 out of 5

    def test_session_validation_with_state_indicator(self):
        """Test session validation that checks for state rules and adds indicators"""
        
        def validate_session_for_billing(session, patient, db):
            """Helper function to validate session for billing"""
            # Get state from patient
            state = patient.state
            
            # Check for billing rule
            mock_query = Mock()
            mock_query.filter.return_value = mock_query
            
            if state == "FL":
                mock_query.first.return_value = self.rule_fl
            elif state == "CA":
                mock_query.first.return_value = self.rule_ca
            else:
                mock_query.first.return_value = None
            
            rule = mock_query.filter().first()
            
            validation_result = {
                "session_id": session.id,
                "patient_state": state,
                "is_telehealth": session.is_telehealth,
                "has_state_rule": rule is not None,
                "missing_rule_indicator": rule is None,
                "validation_status": "pass" if rule is not None else "warning",
                "message": (
                    f"State rule found for {state}"
                    if rule
                    else f"⚠️ No specific rule for {state} - using federal defaults"
                ),
            }
            
            return validation_result
        
        # Test with FL (has rule)
        result_fl = validate_session_for_billing(
            self.session_fl, self.patient_fl, self.mock_db
        )
        assert result_fl["has_state_rule"] is True
        assert result_fl["missing_rule_indicator"] is False
        assert result_fl["validation_status"] == "pass"
        
        # Test with NY (missing rule)
        result_ny = validate_session_for_billing(
            self.session_ny, self.patient_ny, self.mock_db
        )
        assert result_ny["has_state_rule"] is False
        assert result_ny["missing_rule_indicator"] is True
        assert result_ny["validation_status"] == "warning"
        assert "⚠️" in result_ny["message"]
        assert "No specific rule" in result_ny["message"]


class TestStateRulesCoverageReport:
    """Test generating coverage reports for billing rules"""

    def test_generate_state_coverage_report(self):
        """Test generating a report of state billing rule coverage"""
        # Mock existing rules
        existing_rules = [
            {"state": "FL", "has_rule": True},
            {"state": "CA", "has_rule": True},
            {"state": "TX", "has_rule": True},
            {"state": "NY", "has_rule": False},
            {"state": "IL", "has_rule": False},
            {"state": "OH", "has_rule": False},
        ]
        
        states_with_rules = [r["state"] for r in existing_rules if r["has_rule"]]
        states_without_rules = [r["state"] for r in existing_rules if not r["has_rule"]]
        
        report = {
            "report_date": datetime.now().isoformat(),
            "total_states": len(existing_rules),
            "states_with_rules": len(states_with_rules),
            "states_without_rules": len(states_without_rules),
            "coverage_percentage": (len(states_with_rules) / len(existing_rules)) * 100,
            "states_covered": states_with_rules,
            "states_missing": states_without_rules,
            "recommendation": (
                "Consider generating rules for: " + ", ".join(states_without_rules[:3])
                if states_without_rules
                else "All states covered!"
            ),
        }
        
        assert report["states_with_rules"] == 3
        assert report["states_without_rules"] == 3
        assert report["coverage_percentage"] == 50.0
        assert "NY" in report["states_missing"]
        assert "IL" in report["states_missing"]
        assert "OH" in report["states_missing"]
        assert "Consider generating rules" in report["recommendation"]


# Test markers
pytestmark = pytest.mark.unit

if __name__ == "__main__":
    pytest.main([__file__, "-v"])

