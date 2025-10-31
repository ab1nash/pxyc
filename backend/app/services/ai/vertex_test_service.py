"""
Vertex AI Test Service
Simple service to verify Vertex AI connectivity and configuration
"""
from typing import Dict, Any
from google.cloud import aiplatform
from app.core.ai_core.vertex_client import VertexAIClient
from app.core.logging_core import Logger, LogAction


class VertexAITestService(VertexAIClient):
    """
    Test service for verifying Vertex AI setup
    Use this to confirm GCP configuration is correct
    """
    
    def test_connection(self) -> Dict[str, Any]:
        """
        Test basic connectivity to Vertex AI
        
        Returns:
            Dictionary with connection status and details
        """
        try:
            self._log_ai_request(
                service="vertex_test",
                operation="test_connection"
            )
            
            # Simple test: list datasets (will be empty initially)
            # This confirms authentication and API access
            datasets = aiplatform.TabularDataset.list(
                filter=f"display_name=\"test_connection_probe\"",
                order_by="create_time"
            )
            
            result = {
                "success": True,
                "message": "Vertex AI connection successful",
                "project_id": self.config.project_id,
                "location": self.config.location,
                "api_accessible": True
            }
            
            self._log_ai_response(
                service="vertex_test",
                operation="test_connection",
                success=True
            )
            
            return result
            
        except Exception as e:
            return self._handle_vertex_error(
                error=e,
                operation="test_connection"
            )
    
    def test_storage_access(self) -> Dict[str, Any]:
        """
        Test GCS bucket access for training data
        
        Returns:
            Dictionary with storage access status
        """
        try:
            from google.cloud import storage
            
            self._log_ai_request(
                service="vertex_test",
                operation="test_storage_access"
            )
            
            # Test bucket access
            storage_client = storage.Client(project=self.config.project_id)
            bucket = storage_client.bucket(self.config.training_data_bucket)
            
            # Check if bucket exists
            exists = bucket.exists()
            
            result = {
                "success": True,
                "bucket_name": self.config.training_data_bucket,
                "bucket_exists": exists,
                "message": "Storage access verified" if exists else "Bucket not found"
            }
            
            self._log_ai_response(
                service="vertex_test",
                operation="test_storage_access",
                success=True,
                metadata={"bucket_exists": exists}
            )
            
            return result
            
        except Exception as e:
            return self._handle_vertex_error(
                error=e,
                operation="test_storage_access"
            )
    
    def get_configuration_status(self) -> Dict[str, Any]:
        """
        Get current Vertex AI configuration status
        
        Returns:
            Dictionary with configuration details
        """
        return {
            "project_id": self.config.project_id,
            "region": self.config.region,
            "location": self.config.location,
            "training_data_bucket": self.config.training_data_bucket,
            "session_coding_endpoint": self.config.session_coding_endpoint,
            "denial_prediction_endpoint": self.config.denial_prediction_endpoint,
            "search_datastore_id": self.config.search_datastore_id,
            "credentials_configured": self.config.credentials_path is not None
        }

