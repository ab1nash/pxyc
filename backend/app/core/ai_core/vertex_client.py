"""
Vertex AI Base Client
Base class for all Vertex AI service interactions
Handles authentication, error handling, and common operations
"""
from typing import Optional, Any, Dict
from google.cloud import aiplatform
from google.api_core import exceptions as gcp_exceptions
from app.core.ai_core.vertex_config import get_vertex_config
from app.core.logging_core import Logger, LogAction


class VertexAIClient:
    """
    Base client for Vertex AI services
    Provides common functionality for all AI services
    """
    
    def __init__(self):
        self.config = get_vertex_config()
        self._initialize_vertex_ai()
    
    def _initialize_vertex_ai(self):
        """Initialize Vertex AI SDK"""
        try:
            aiplatform.init(
                project=self.config.project_id,
                location=self.config.location,
                credentials=self._get_credentials()
            )
            
            Logger.log(
                action=LogAction.SYSTEM_EVENT,
                details={
                    "event": "vertex_ai_initialized",
                    "project": self.config.project_id,
                    "location": self.config.location
                }
            )
        except Exception as e:
            Logger.log(
                action=LogAction.SYSTEM_ERROR,
                details={
                    "error": "vertex_ai_init_failed",
                    "message": str(e)
                }
            )
            raise
    
    def _get_credentials(self):
        """Get GCP credentials"""
        # If credentials path is specified, use it
        # Otherwise, fall back to default application credentials
        if self.config.credentials_path:
            from google.oauth2 import service_account
            return service_account.Credentials.from_service_account_file(
                self.config.credentials_path
            )
        return None  # Use default credentials
    
    def _handle_vertex_error(
        self,
        error: Exception,
        operation: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Standardized error handling for Vertex AI operations
        
        Args:
            error: The exception that occurred
            operation: Description of the operation
            context: Additional context for logging
            
        Returns:
            Standardized error response
        """
        error_details = {
            "operation": operation,
            "error_type": type(error).__name__,
            "error_message": str(error),
            **(context or {})
        }
        
        # Log the error
        Logger.log(
            action=LogAction.AI_ERROR,
            details=error_details
        )
        
        # Map GCP exceptions to user-friendly messages
        if isinstance(error, gcp_exceptions.NotFound):
            return {
                "success": False,
                "error": "Resource not found",
                "message": "The requested AI model or endpoint was not found",
                "details": error_details
            }
        elif isinstance(error, gcp_exceptions.PermissionDenied):
            return {
                "success": False,
                "error": "Permission denied",
                "message": "Insufficient permissions to access Vertex AI",
                "details": error_details
            }
        elif isinstance(error, gcp_exceptions.ResourceExhausted):
            return {
                "success": False,
                "error": "Quota exceeded",
                "message": "API quota exceeded. Please try again later",
                "details": error_details
            }
        elif isinstance(error, gcp_exceptions.DeadlineExceeded):
            return {
                "success": False,
                "error": "Timeout",
                "message": "Request timed out. Please try again",
                "details": error_details
            }
        else:
            return {
                "success": False,
                "error": "AI service error",
                "message": "An error occurred while processing your request",
                "details": error_details
            }
    
    def _log_ai_request(
        self,
        service: str,
        operation: str,
        user_id: Optional[str] = None,
        clinic_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Log AI service request for audit trail"""
        Logger.log(
            action=LogAction.AI_REQUEST,
            user_id=user_id,
            clinic_id=clinic_id,
            details={
                "service": service,
                "operation": operation,
                "timestamp": None,  # Will be auto-populated by logger
                **(metadata or {})
            }
        )
    
    def _log_ai_response(
        self,
        service: str,
        operation: str,
        success: bool,
        user_id: Optional[str] = None,
        clinic_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Log AI service response for audit trail"""
        Logger.log(
            action=LogAction.AI_RESPONSE,
            user_id=user_id,
            clinic_id=clinic_id,
            details={
                "service": service,
                "operation": operation,
                "success": success,
                **(metadata or {})
            }
        )

