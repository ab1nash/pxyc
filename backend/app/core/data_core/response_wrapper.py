"""
Response Wrapper for API endpoints with error handling
Provides consistent error reporting and graceful degradation
"""
import logging
from typing import Any, Dict, List, Optional, Union
from datetime import datetime
from pydantic import BaseModel

logger = logging.getLogger(__name__)


class ErrorDetail(BaseModel):
    """Detailed error information"""
    field: str
    message: str
    original_value: Any = None
    timestamp: str
    type: str = "error"  # error, warning, info


class WarningDetail(BaseModel):
    """Detailed warning information"""
    field: str
    message: str
    original_value: Any = None
    timestamp: str


class APIResponse(BaseModel):
    """Standard API response wrapper with error handling"""
    success: bool
    data: Any = None
    errors: List[ErrorDetail] = []
    warnings: List[WarningDetail] = []
    metadata: Dict[str, Any] = {}
    timestamp: str = None

    def __init__(self, **data):
        if data.get('timestamp') is None:
            data['timestamp'] = datetime.utcnow().isoformat()
        super().__init__(**data)

    @classmethod
    def success_response(cls, data: Any = None, metadata: Dict[str, Any] = None) -> 'APIResponse':
        """Create a successful response"""
        return cls(
            success=True,
            data=data,
            metadata=metadata or {}
        )

    @classmethod
    def error_response(cls, errors: List[ErrorDetail], data: Any = None, metadata: Dict[str, Any] = None) -> 'APIResponse':
        """Create an error response"""
        return cls(
            success=False,
            data=data,
            errors=errors,
            metadata=metadata or {}
        )

    @classmethod
    def partial_success_response(cls, data: Any, errors: List[ErrorDetail] = None, warnings: List[WarningDetail] = None, metadata: Dict[str, Any] = None) -> 'APIResponse':
        """Create a partial success response (some data failed but some succeeded)"""
        return cls(
            success=True,  # Still success because we got some data
            data=data,
            errors=errors or [],
            warnings=warnings or [],
            metadata=metadata or {}
        )


class ResponseBuilder:
    """Builder for creating API responses with error handling"""
    
    def __init__(self):
        self.data = None
        self.errors = []
        self.warnings = []
        self.metadata = {}
        self.success = True

    def add_data(self, data: Any) -> 'ResponseBuilder':
        """Add successful data"""
        self.data = data
        return self

    def add_error(self, field: str, message: str, original_value: Any = None) -> 'ResponseBuilder':
        """Add an error"""
        self.errors.append(ErrorDetail(
            field=field,
            message=message,
            original_value=original_value,
            timestamp=datetime.utcnow().isoformat(),
            type="error"
        ))
        return self

    def add_warning(self, field: str, message: str, original_value: Any = None) -> 'ResponseBuilder':
        """Add a warning"""
        self.warnings.append(WarningDetail(
            field=field,
            message=message,
            original_value=original_value,
            timestamp=datetime.utcnow().isoformat()
        ))
        return self

    def add_metadata(self, key: str, value: Any) -> 'ResponseBuilder':
        """Add metadata"""
        self.metadata[key] = value
        return self

    def set_success(self, success: bool) -> 'ResponseBuilder':
        """Set success status"""
        self.success = success
        return self

    def build(self) -> APIResponse:
        """Build the final response"""
        if self.errors and not self.data:
            # Complete failure
            return APIResponse.error_response(
                errors=self.errors,
                metadata=self.metadata
            )
        elif self.errors and self.data:
            # Partial success
            return APIResponse.partial_success_response(
                data=self.data,
                errors=self.errors,
                warnings=self.warnings,
                metadata=self.metadata
            )
        else:
            # Complete success
            return APIResponse.success_response(
                data=self.data,
                metadata=self.metadata
            )


def handle_validation_errors(validation_errors: List[Dict[str, Any]], context: str = "validation") -> List[ErrorDetail]:
    """Convert validation errors to ErrorDetail objects"""
    errors = []
    
    for error in validation_errors:
        field = error.get("field", "unknown")
        message = error.get("message", "Validation error")
        original_value = error.get("original_value")
        
        # Log the error for monitoring
        logger.warning(f"Data validation error in {context}: {field} - {message}")
        
        errors.append(ErrorDetail(
            field=field,
            message=message,
            original_value=original_value,
            timestamp=datetime.utcnow().isoformat(),
            type=error.get("type", "error")
        ))
    
    return errors


def log_data_corruption(field: str, original_value: Any, context: str = "unknown"):
    """Log data corruption for monitoring and alerting"""
    logger.error(f"Data corruption detected in {context}: field={field}, value={original_value}, type={type(original_value).__name__}")


def create_error_summary(errors: List[ErrorDetail]) -> str:
    """Create a human-readable error summary"""
    if not errors:
        return "No errors"
    
    error_counts = {}
    for error in errors:
        field = error.field
        if field not in error_counts:
            error_counts[field] = 0
        error_counts[field] += 1
    
    summary_parts = []
    for field, count in error_counts.items():
        if count == 1:
            summary_parts.append(f"{field}: 1 error")
        else:
            summary_parts.append(f"{field}: {count} errors")
    
    return "; ".join(summary_parts)
