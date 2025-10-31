"""
Activity Logger for GCP Cloud Logging
Lightweight, modular logging system for user activities and security events
"""
from typing import Optional, Dict, Any, Protocol
from datetime import datetime
import google.cloud.logging as cloud_logging
from google.cloud.logging_v2.handlers import CloudLoggingHandler
import logging
import sys
import os
from .enums import LogAction, LogSeverity


class LogHandler(Protocol):
    """Protocol for log handlers (allows extensibility)"""
    def log(self, severity: str, message: str, **kwargs) -> None:
        ...


class GCPLogHandler:
    """GCP Cloud Logging handler"""

    def __init__(self):
        self.client = None
        self.logger = None
        self.is_local = self._is_local_environment()
        if not self.is_local:
            self._initialize()
        else:
            # Local development - use simple logging
            logging.basicConfig(
                level=logging.INFO, format="[%(levelname)s] %(message)s"
            )

    def _is_local_environment(self) -> bool:
        """Check if running in local development environment"""
        # Check for common local indicators
        is_local = (
            os.getenv("ENVIRONMENT", "").lower() in ["local", "development", "dev"]
            or os.getenv("K_SERVICE") is None  # K_SERVICE is set in Cloud Run
        )
        return is_local

    def _initialize(self):
        """
        Initialize GCP logging client
        Uses Application Default Credentials (automatic in Cloud Run/GCP)
        Only called when NOT in local environment
        """
        try:
            self.client = cloud_logging.Client()
            self.logger = self.client.logger("pxyc-activity-log")
        except Exception as e:
            # Fallback to stderr if GCP not available (stderr is captured by GCP)
            sys.stderr.write(f"[LOGGING] GCP Cloud Logging unavailable: {e}\n")
            sys.stderr.write("[LOGGING] Falling back to stderr logging\n")
            sys.stderr.flush()
            logging.basicConfig(level=logging.INFO)

    def log(self, severity: str, message: str, **kwargs) -> None:
        """
        Write log to GCP or local console
        Skips GCP Cloud Logging when running locally
        """
        try:
            # Local development - use simple console logging
            if self.is_local:
                log_level = getattr(logging, severity, logging.INFO)
                logging.log(log_level, f"{message} | {kwargs}")
                return

            # Production - use GCP Cloud Logging
            if self.logger:
                self.logger.log_struct(
                    {
                        "message": message,
                        **kwargs
                    },
                    severity=severity
                )
            else:
                # Fallback to stderr (GCP captures this automatically)
                log_level = getattr(logging, severity, logging.INFO)
                logging.log(log_level, f"{message} | {kwargs}")
        except Exception as e:
            # Critical: Never let logging failures crash the app
            # Write to stderr (GCP captures this)
            sys.stderr.write(f"[LOGGING ERROR] Failed to log: {e}\n")
            sys.stderr.write(f"[LOGGING ERROR] Original message: {message}\n")
            sys.stderr.flush()


class Logger:
    """
    Main activity logger with GCP integration
    
    Usage:
        from app.core.logging_core import Logger
        
        Logger.log(
            action=LogAction.LOGIN_SUCCESS,
            user_id="123",
            clinic_id="clinic1"
        )
    """
    _instance: Optional['Logger'] = None
    _handler: Optional[LogHandler] = None
    
    def __new__(cls):
        """Singleton pattern"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._handler = GCPLogHandler()
        return cls._instance
    
    @classmethod
    def set_handler(cls, handler: LogHandler) -> None:
        """Set custom log handler (for testing or extension)"""
        cls._handler = handler
    
    @classmethod
    def log(
        cls,
        action: LogAction,
        user_id: Optional[str] = None,
        username: Optional[str] = None,
        clinic_id: Optional[str] = None,
        ip_address: Optional[str] = None,
        severity: LogSeverity = LogSeverity.INFO,
        resource_id: Optional[str] = None,
        resource_type: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None
    ) -> None:
        """
        Log user activity to GCP (fail-safe: never crashes the app)
        
        Args:
            action: Type of action performed
            user_id: ID of the user performing the action
            username: Username of the user
            clinic_id: ID of the clinic
            ip_address: IP address of the client
            severity: Log severity level
            resource_id: ID of the resource accessed/modified
            resource_type: Type of resource (patient, session, claim, etc.)
            details: Additional details as dictionary
            error: Error message if applicable
        """
        try:
            if cls._handler is None:
                cls._handler = GCPLogHandler()
            
            log_data = {
                "timestamp": datetime.utcnow().isoformat(),
                "action": action.value if isinstance(action, LogAction) else action,
                # Note: severity is passed separately to log(), not in log_data
            }
            
            # Add optional fields only if provided
            if user_id:
                log_data["user_id"] = user_id
            if username:
                log_data["username"] = username
            if clinic_id:
                log_data["clinic_id"] = clinic_id
            if ip_address:
                log_data["ip_address"] = ip_address
            if resource_id:
                log_data["resource_id"] = resource_id
            if resource_type:
                log_data["resource_type"] = resource_type
            if error:
                log_data["error"] = error
            if details:
                log_data["details"] = details
            
            message = f"[{action.value if isinstance(action, LogAction) else action}] "
            if username:
                message += f"User: {username} "
            if clinic_id:
                message += f"Clinic: {clinic_id} "
            if resource_type and resource_id:
                message += f"{resource_type}: {resource_id}"
            
            # Pass severity as parameter, not in log_data to avoid conflict
            cls._handler.log(
                severity=severity.value if isinstance(severity, LogSeverity) else severity,
                message=message.strip(),
                **log_data
            )
        except Exception as e:
            # CRITICAL: Never let logging failures crash the app
            # Write to stderr (GCP captures this automatically)
            sys.stderr.write(f"[LOGGING CRITICAL ERROR] Logging system failed: {e}\n")
            sys.stderr.flush()
    
    @classmethod
    def auth_event(
        cls,
        action: LogAction,
        username: str,
        clinic_id: str,
        ip_address: Optional[str] = None,
        success: bool = True,
        error: Optional[str] = None
    ) -> None:
        """Log authentication event"""
        severity = LogSeverity.INFO if success else LogSeverity.WARNING
        cls.log(
            action=action,
            username=username,
            clinic_id=clinic_id,
            ip_address=ip_address,
            severity=severity,
            error=error
        )
    
    @classmethod
    def data_access(
        cls,
        action: LogAction,
        user_id: str,
        username: str,
        clinic_id: str,
        resource_type: str,
        resource_id: str,
        ip_address: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log data access event"""
        cls.log(
            action=action,
            user_id=user_id,
            username=username,
            clinic_id=clinic_id,
            resource_type=resource_type,
            resource_id=resource_id,
            ip_address=ip_address,
            severity=LogSeverity.INFO,
            details=details
        )
    
    @classmethod
    def security_event(
        cls,
        action: LogAction,
        user_id: Optional[str] = None,
        username: Optional[str] = None,
        clinic_id: Optional[str] = None,
        ip_address: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log security-related event"""
        cls.log(
            action=action,
            user_id=user_id,
            username=username,
            clinic_id=clinic_id,
            ip_address=ip_address,
            severity=LogSeverity.WARNING,
            details=details
        )
    
    @classmethod
    def error_event(
        cls,
        action: LogAction,
        error: str,
        user_id: Optional[str] = None,
        username: Optional[str] = None,
        clinic_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ) -> None:
        """Log error event"""
        cls.log(
            action=action,
            user_id=user_id,
            username=username,
            clinic_id=clinic_id,
            severity=LogSeverity.ERROR,
            error=error,
            details=details
        )
