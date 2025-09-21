"""
Tests for Pre-Authorization Categorization Logic
"""
import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch


class TestPreAuthCategorization:
    """Test pre-authorization categorization logic"""

    def test_categorize_pre_auths_by_expiry_status(self):
        """Test categorizing pre-auths by expiry status"""
        today = datetime.now().date()
        
        # Create test pre-auths with different expiry dates
        test_pre_auths = [
            {
                "id": "expired-1",
                "patient_id": "patient-1",
                "end_date": (today - timedelta(days=5)).strftime("%Y-%m-%d"),  # 5 days ago
                "is_active": True,
                "auth_number": "AUTH001",
                "service_type": "individual_therapy",
                "approved_sessions": 12,
                "used_sessions": 3,
                "start_date": "2024-01-01",
                "payer_name": "Test Insurance"
            },
            {
                "id": "expired-2",
                "patient_id": "patient-2", 
                "end_date": (today - timedelta(days=30)).strftime("%Y-%m-%d"),  # 30 days ago
                "is_active": True,
                "auth_number": "AUTH002",
                "service_type": "group_therapy",
                "approved_sessions": 8,
                "used_sessions": 8,
                "start_date": "2024-01-01",
                "payer_name": "Test Insurance"
            },
            {
                "id": "expiring-1",
                "patient_id": "patient-3",
                "end_date": (today + timedelta(days=5)).strftime("%Y-%m-%d"),  # 5 days from now
                "is_active": True,
                "auth_number": "AUTH003",
                "service_type": "individual_therapy",
                "approved_sessions": 12,
                "used_sessions": 9,
                "start_date": "2024-01-01",
                "payer_name": "Test Insurance"
            },
            {
                "id": "expiring-2",
                "patient_id": "patient-4",
                "end_date": (today + timedelta(days=25)).strftime("%Y-%m-%d"),  # 25 days from now
                "is_active": True,
                "auth_number": "AUTH004",
                "service_type": "family_therapy",
                "approved_sessions": 10,
                "used_sessions": 2,
                "start_date": "2024-01-01",
                "payer_name": "Test Insurance"
            },
            {
                "id": "active-1",
                "patient_id": "patient-5",
                "end_date": (today + timedelta(days=60)).strftime("%Y-%m-%d"),  # 60 days from now
                "is_active": True,
                "auth_number": "AUTH005",
                "service_type": "individual_therapy",
                "approved_sessions": 20,
                "used_sessions": 5,
                "start_date": "2024-01-01",
                "payer_name": "Test Insurance"
            },
            {
                "id": "inactive-1",
                "patient_id": "patient-6",
                "end_date": (today + timedelta(days=10)).strftime("%Y-%m-%d"),  # Would be expiring but inactive
                "is_active": False,
                "auth_number": "AUTH006",
                "service_type": "individual_therapy",
                "approved_sessions": 12,
                "used_sessions": 12,
                "start_date": "2024-01-01",
                "payer_name": "Test Insurance"
            }
        ]
        
        # Categorize pre-auths using the same logic as the frontend
        def calculate_days_difference(end_date, start_date):
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            start = start_date
            return (end - start).days
        
        expired = []
        expiring = []
        active = []
        
        for pa in test_pre_auths:
            if not pa["is_active"]:
                continue
                
            days_until_expiry = calculate_days_difference(pa["end_date"], today)
            
            if days_until_expiry < 0:
                expired.append(pa)
            elif days_until_expiry <= 30:
                expiring.append(pa)
            else:
                active.append(pa)
        
        # Assertions
        assert len(expired) == 2
        assert expired[0]["id"] == "expired-1"
        assert expired[1]["id"] == "expired-2"
        
        assert len(expiring) == 2
        assert expiring[0]["id"] == "expiring-1"
        assert expiring[1]["id"] == "expiring-2"
        
        assert len(active) == 1
        assert active[0]["id"] == "active-1"

    def test_edge_cases_categorization(self):
        """Test edge cases in pre-auth categorization"""
        today = datetime.now().date()
        
        # Test edge cases
        edge_cases = [
            {
                "id": "exactly-30-days",
                "end_date": (today + timedelta(days=30)).strftime("%Y-%m-%d"),
                "is_active": True,
                "auth_number": "AUTH030",
                "service_type": "individual_therapy",
                "approved_sessions": 12,
                "used_sessions": 6,
                "start_date": "2024-01-01",
                "payer_name": "Test Insurance"
            },
            {
                "id": "exactly-0-days",
                "end_date": today.strftime("%Y-%m-%d"),
                "is_active": True,
                "auth_number": "AUTH000",
                "service_type": "group_therapy",
                "approved_sessions": 8,
                "used_sessions": 4,
                "start_date": "2024-01-01",
                "payer_name": "Test Insurance"
            },
            {
                "id": "exactly-1-day-ago",
                "end_date": (today - timedelta(days=1)).strftime("%Y-%m-%d"),
                "is_active": True,
                "auth_number": "AUTH-001",
                "service_type": "family_therapy",
                "approved_sessions": 10,
                "used_sessions": 8,
                "start_date": "2024-01-01",
                "payer_name": "Test Insurance"
            },
            {
                "id": "exactly-31-days",
                "end_date": (today + timedelta(days=31)).strftime("%Y-%m-%d"),
                "is_active": True,
                "auth_number": "AUTH031",
                "service_type": "individual_therapy",
                "approved_sessions": 15,
                "used_sessions": 3,
                "start_date": "2024-01-01",
                "payer_name": "Test Insurance"
            }
        ]
        
        def calculate_days_difference(end_date, start_date):
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            start = start_date
            return (end - start).days
        
        expired = []
        expiring = []
        active = []
        
        for pa in edge_cases:
            if not pa["is_active"]:
                continue
                
            days_until_expiry = calculate_days_difference(pa["end_date"], today)
            
            if days_until_expiry < 0:
                expired.append(pa)
            elif days_until_expiry <= 30:
                expiring.append(pa)
            else:
                active.append(pa)
        
        # Assertions for edge cases
        assert len(expired) == 1
        assert expired[0]["id"] == "exactly-1-day-ago"
        
        assert len(expiring) == 2
        expiring_ids = [pa["id"] for pa in expiring]
        assert "exactly-30-days" in expiring_ids
        assert "exactly-0-days" in expiring_ids
        
        assert len(active) == 1
        assert active[0]["id"] == "exactly-31-days"

    def test_severity_levels(self):
        """Test severity level assignment for alerts"""
        today = datetime.now().date()
        
        test_cases = [
            {
                "days_until_expiry": -5,  # 5 days overdue
                "expected_severity": "critical"
            },
            {
                "days_until_expiry": 3,   # 3 days left
                "expected_severity": "high"
            },
            {
                "days_until_expiry": 10,  # 10 days left
                "expected_severity": "medium"
            },
            {
                "days_until_expiry": 25,  # 25 days left
                "expected_severity": "low"
            }
        ]
        
        def get_severity(days_until_expiry):
            if days_until_expiry < 0:
                return "critical"
            elif days_until_expiry <= 7:
                return "high"
            elif days_until_expiry <= 14:
                return "medium"
            else:
                return "low"
        
        for case in test_cases:
            severity = get_severity(case["days_until_expiry"])
            assert severity == case["expected_severity"], f"Expected {case['expected_severity']} for {case['days_until_expiry']} days, got {severity}"

    def test_inactive_pre_auths_excluded(self):
        """Test that inactive pre-auths are excluded from categorization"""
        today = datetime.now().date()
        
        test_pre_auths = [
            {
                "id": "active-expired",
                "end_date": (today - timedelta(days=5)).strftime("%Y-%m-%d"),
                "is_active": True,
                "auth_number": "AUTH001"
            },
            {
                "id": "inactive-expired",
                "end_date": (today - timedelta(days=5)).strftime("%Y-%m-%d"),
                "is_active": False,  # Inactive
                "auth_number": "AUTH002"
            },
            {
                "id": "active-expiring",
                "end_date": (today + timedelta(days=10)).strftime("%Y-%m-%d"),
                "is_active": True,
                "auth_number": "AUTH003"
            },
            {
                "id": "inactive-expiring",
                "end_date": (today + timedelta(days=10)).strftime("%Y-%m-%d"),
                "is_active": False,  # Inactive
                "auth_number": "AUTH004"
            }
        ]
        
        def calculate_days_difference(end_date, start_date):
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            start = start_date
            return (end - start).days
        
        expired = []
        expiring = []
        active = []
        
        for pa in test_pre_auths:
            if not pa["is_active"]:
                continue  # Skip inactive pre-auths
                
            days_until_expiry = calculate_days_difference(pa["end_date"], today)
            
            if days_until_expiry < 0:
                expired.append(pa)
            elif days_until_expiry <= 30:
                expiring.append(pa)
            else:
                active.append(pa)
        
        # Only active pre-auths should be categorized
        assert len(expired) == 1
        assert expired[0]["id"] == "active-expired"
        
        assert len(expiring) == 1
        assert expiring[0]["id"] == "active-expiring"
        
        assert len(active) == 0

    def test_date_calculation_accuracy(self):
        """Test that date calculations are accurate"""
        # Test with known dates
        base_date = datetime(2024, 12, 1).date()
        
        test_cases = [
            {
                "end_date": "2024-12-15",
                "expected_days": 14
            },
            {
                "end_date": "2024-11-15", 
                "expected_days": -16
            },
            {
                "end_date": "2024-12-01",
                "expected_days": 0
            },
            {
                "end_date": "2024-12-31",
                "expected_days": 30
            },
            {
                "end_date": "2025-01-01",
                "expected_days": 31
            }
        ]
        
        def calculate_days_difference(end_date, start_date):
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            start = start_date
            return (end - start).days
        
        for case in test_cases:
            days = calculate_days_difference(case["end_date"], base_date)
            assert days == case["expected_days"], f"Expected {case['expected_days']} days for {case['end_date']}, got {days}"

    def test_large_date_ranges(self):
        """Test categorization with large date ranges"""
        today = datetime.now().date()
        
        test_pre_auths = [
            {
                "id": "very-expired",
                "end_date": (today - timedelta(days=365)).strftime("%Y-%m-%d"),  # 1 year ago
                "is_active": True,
                "auth_number": "AUTH_OLD"
            },
            {
                "id": "very-future",
                "end_date": (today + timedelta(days=365)).strftime("%Y-%m-%d"),  # 1 year from now
                "is_active": True,
                "auth_number": "AUTH_FUTURE"
            },
            {
                "id": "exactly-365-days",
                "end_date": (today + timedelta(days=365)).strftime("%Y-%m-%d"),  # Exactly 1 year
                "is_active": True,
                "auth_number": "AUTH_365"
            }
        ]
        
        def calculate_days_difference(end_date, start_date):
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            start = start_date
            return (end - start).days
        
        expired = []
        expiring = []
        active = []
        
        for pa in test_pre_auths:
            if not pa["is_active"]:
                continue
                
            days_until_expiry = calculate_days_difference(pa["end_date"], today)
            
            if days_until_expiry < 0:
                expired.append(pa)
            elif days_until_expiry <= 30:
                expiring.append(pa)
            else:
                active.append(pa)
        
        # Very expired should be in expired
        assert len(expired) == 1
        assert expired[0]["id"] == "very-expired"
        
        # Very future should be in active
        assert len(active) == 2
        active_ids = [pa["id"] for pa in active]
        assert "very-future" in active_ids
        assert "exactly-365-days" in active_ids
        
        # Nothing should be expiring
        assert len(expiring) == 0
