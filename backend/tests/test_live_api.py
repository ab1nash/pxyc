"""
Live API Connection Tests
Tests against the running API server

NOTE: These tests are currently skipped due to authentication issues.
Use test_api_connection.py for CRUD testing with proper auth mocking.
"""

import pytest
import requests
import time
import subprocess
import os
import signal
import sys


@pytest.mark.skip(
    reason="Live API tests require authentication setup - use test_api_connection.py instead"
)
class TestLiveAPIConnection:
    """Test live API connection with real HTTP requests"""

    @classmethod
    def setup_class(cls):
        """Start the API server for testing"""
        cls.server_process = None
        cls.base_url = "http://localhost:8001"
        
        # Check if server is already running
        try:
            response = requests.get(f"{cls.base_url}/health", timeout=5)
            if response.status_code == 200:
                print("✅ API server already running")
                return
        except requests.exceptions.RequestException:
            pass
        
        # Start the server
        print("🚀 Starting API server for testing...")
        env = os.environ.copy()
        env.update({
            "DATABASE_URL": "sqlite:///./test_live.db",
            "PORT": "8001",
            "DEBUG": "True"
        })
        
        try:
            cls.server_process = subprocess.Popen(
                [sys.executable, "main.py"],
                cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Wait for server to start
            for _ in range(30):  # Wait up to 30 seconds
                try:
                    response = requests.get(f"{cls.base_url}/health", timeout=2)
                    if response.status_code == 200:
                        print("✅ API server started successfully")
                        break
                except requests.exceptions.RequestException:
                    time.sleep(1)
            else:
                raise Exception("Server failed to start within 30 seconds")
                
        except Exception as e:
            print(f"❌ Failed to start server: {e}")
            if cls.server_process:
                cls.server_process.terminate()
            raise

    @classmethod
    def teardown_class(cls):
        """Stop the API server"""
        if cls.server_process:
            print("🛑 Stopping API server...")
            cls.server_process.terminate()
            cls.server_process.wait()

    @pytest.mark.api
    def test_health_check(self):
        """Test health check endpoint"""
        response = requests.get(f"{self.base_url}/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "pxyc-backend"

    @pytest.mark.api
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = requests.get(f"{self.base_url}/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data

    @pytest.mark.api
    def test_cors_headers(self):
        """Test CORS headers"""
        response = requests.options(
            f"{self.base_url}/api/v1/patients/",
            headers={
                "Origin": "http://localhost:3001",
                "Access-Control-Request-Method": "GET"
            }
        )
        assert response.status_code == 200
        assert "access-control-allow-origin" in response.headers

    @pytest.mark.api
    def test_all_api_endpoints_exist(self):
        """Test all main API endpoints are accessible"""
        endpoints = [
            "/api/v1/patients/",
            "/api/v1/sessions/",
            "/api/v1/claims/",
            "/api/v1/users/",
            "/api/v1/medical-codes/",
            "/api/v1/auth/login"
        ]
        
        for endpoint in endpoints:
            response = requests.get(f"{self.base_url}{endpoint}")
            # Should return 200, 401, or 422, but not 404
            assert response.status_code != 404, f"Endpoint {endpoint} not found"

    @pytest.mark.api
    def test_patient_crud_operations(self):
        """Test patient CRUD operations with live API"""
        # Test data
        patient_data = {
            "demographics": {
                "first_name": "John",
                "last_name": "Doe",
                "date_of_birth": "1990-01-01",
                "gender": "Male",
                "phone": "+1234567890",
                "email": "john.doe@example.com",
                "address": {
                    "street": "123 Main St",
                    "city": "Anytown",
                    "state": "CA",
                    "zip_code": "12345"
                }
            },
            "insurance": {
                "insurance_name": "Test Insurance",
                "policy_number": "POL123456",
                "group_number": "GRP789",
                "subscriber_id": "SUB123456",
                "relationship_to_subscriber": "Self",
                "effective_date": "2024-01-01",
                "expiration_date": "2024-12-31"
            },
            "notes": "Test patient notes"
        }
        
        # Create patient
        create_response = requests.post(
            f"{self.base_url}/api/v1/patients/",
            json=patient_data
        )
        assert create_response.status_code == 200
        patient_id = create_response.json()["id"]
        
        # Read patient
        get_response = requests.get(f"{self.base_url}/api/v1/patients/{patient_id}")
        assert get_response.status_code == 200
        assert get_response.json()["id"] == patient_id
        
        # Update patient
        update_data = {"notes": "Updated notes"}
        update_response = requests.put(
            f"{self.base_url}/api/v1/patients/{patient_id}",
            json=update_data
        )
        assert update_response.status_code == 200
        
        # Delete patient
        delete_response = requests.delete(f"{self.base_url}/api/v1/patients/{patient_id}")
        assert delete_response.status_code == 200

    @pytest.mark.api
    def test_error_handling(self):
        """Test API error handling"""
        # Test 404 error
        response = requests.get(f"{self.base_url}/api/v1/patients/nonexistent-id")
        assert response.status_code == 404
        
        # Test validation error
        invalid_data = {"invalid": "data"}
        response = requests.post(f"{self.base_url}/api/v1/patients/", json=invalid_data)
        assert response.status_code == 422

    @pytest.mark.api
    def test_api_performance(self):
        """Test API performance with multiple requests"""
        start_time = time.time()
        
        # Make multiple concurrent requests
        import threading
        results = []
        
        def make_request():
            response = requests.get(f"{self.base_url}/api/v1/patients/")
            results.append(response.status_code)
        
        threads = []
        for _ in range(10):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
        
        for thread in threads:
            thread.join()
        
        end_time = time.time()
        
        # All requests should succeed
        assert all(status == 200 for status in results)
        assert len(results) == 10
        assert end_time - start_time < 5  # Should complete within 5 seconds
