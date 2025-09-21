"""
Safe Data Service - Handles data transformation with graceful error handling
"""
import logging
from typing import Any, Dict, List, Optional, Tuple, Type
from datetime import datetime
from sqlalchemy.orm import Session

from app.core.data_core.data_validator import DataValidator, DataTransformationResult
from app.core.data_core.response_wrapper import APIResponse, ResponseBuilder, handle_validation_errors, log_data_corruption

logger = logging.getLogger(__name__)


class SafeDataService:
    """Service for safely handling data transformation and API responses"""
    
    def __init__(self, db: Session):
        self.db = db

    def safe_transform_session_data(self, session_data: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Safely transform session data from database format to API format
        Handles data corruption gracefully
        """
        errors = []
        transformed_data = {}
        
        # Required fields with safe extraction
        required_fields = {
            'id': str,
            'patient_id': str,
            'doctor_id': str,
            'session_date': datetime,
            'duration': int,
            'service_type': str,
            'is_telehealth': bool,
            'assessment': str,
            'diagnosis': str,
            'treatment_plan': str,
            'notes': str,
            'cpt_code': str,
            'cpt_code_manual': bool,
            'is_coded': bool,
            'is_ready_for_claim': bool,
            'created_at': datetime,
            'updated_at': datetime
        }
        
        # Optional list fields that need special handling
        list_fields = {
            'dsm_codes': List[str],
            'icd_codes': List[str],
            'modifiers': List[str]
        }
        
        # Transform required fields
        for field, field_type in required_fields.items():
            original_value = session_data.get(field)
            
            if field_type == str:
                value, field_errors = DataValidator.safe_extract_string(original_value, field)
                transformed_data[field] = value
                errors.extend(field_errors)
                
            elif field_type == int:
                value, field_errors = DataValidator.safe_extract_int(original_value, field)
                transformed_data[field] = value
                errors.extend(field_errors)
                
            elif field_type == bool:
                value, field_errors = DataValidator.safe_extract_bool(original_value, field)
                transformed_data[field] = value
                errors.extend(field_errors)
                
            elif field_type == datetime:
                value, field_errors = DataValidator.safe_extract_datetime(original_value, field)
                if value:
                    transformed_data[field] = value.isoformat()
                else:
                    transformed_data[field] = datetime.utcnow().isoformat()
                    errors.append({
                        "field": field,
                        "message": f"Using current timestamp as fallback for invalid datetime",
                        "original_value": original_value,
                        "type": "warning"
                    })
                errors.extend(field_errors)
        
        # Transform list fields with special handling for JSON corruption
        for field, field_type in list_fields.items():
            original_value = session_data.get(field)
            
            if field_type == List[str]:
                value, field_errors = DataValidator.safe_extract_string_list(original_value, field)
                transformed_data[field] = value
                errors.extend(field_errors)
                
                # Log data corruption for monitoring
                if field_errors and any(e.get("type") == "warning" for e in field_errors):
                    log_data_corruption(field, original_value, "session_data")
        
        # Handle service_type enum conversion
        if 'service_type' in transformed_data:
            service_type = transformed_data['service_type']
            if hasattr(service_type, 'value'):
                transformed_data['service_type'] = service_type.value
            elif isinstance(service_type, str):
                # Already a string, keep as is
                pass
            else:
                transformed_data['service_type'] = str(service_type)
                errors.append({
                    "field": "service_type",
                    "message": f"Converted {type(service_type).__name__} to string",
                    "original_value": service_type,
                    "type": "warning"
                })
        
        return transformed_data, errors

    def safe_create_response_models(self, model_class: Type, data_list: List[Dict[str, Any]], context: str = "unknown") -> Tuple[List[Any], List[Dict[str, Any]]]:
        """
        Safely create response models from raw data
        Returns successful models and detailed error information
        """
        successful_models = []
        all_errors = []
        
        for i, raw_data in enumerate(data_list):
            # First transform the data
            transformed_data, transform_errors = self.safe_transform_session_data(raw_data)
            
            if not transformed_data:
                all_errors.append({
                    "index": i,
                    "data": raw_data,
                    "errors": transform_errors,
                    "warnings": []
                })
                continue
            
            # Try to create the model
            try:
                model_instance = model_class(**transformed_data)
                successful_models.append(model_instance)
                
                # Add transformation warnings as model warnings
                if transform_errors:
                    all_errors.append({
                        "index": i,
                        "data": raw_data,
                        "errors": [],
                        "warnings": transform_errors
                    })
                    
            except Exception as e:
                logger.error(f"Failed to create {model_class.__name__} for {context}[{i}]: {e}")
                all_errors.append({
                    "index": i,
                    "data": raw_data,
                    "errors": [{
                        "field": "model_creation",
                        "message": f"Failed to create model: {str(e)}",
                        "original_value": transformed_data,
                        "type": "error"
                    }],
                    "warnings": transform_errors
                })
        
        return successful_models, all_errors

    def create_safe_api_response(self, data: Any = None, errors: List[Dict[str, Any]] = None, warnings: List[Dict[str, Any]] = None, metadata: Dict[str, Any] = None) -> APIResponse:
        """
        Create a safe API response with proper error handling
        """
        builder = ResponseBuilder()
        
        if data is not None:
            builder.add_data(data)
        
        if errors:
            error_details = handle_validation_errors(errors, "api_response")
            for error in error_details:
                builder.add_error(error.field, error.message, error.original_value)
        
        if warnings:
            for warning in warnings:
                builder.add_warning(warning.get("field", "unknown"), warning.get("message", "Warning"), warning.get("original_value"))
        
        if metadata:
            for key, value in metadata.items():
                builder.add_metadata(key, value)
        
        return builder.build()

    def create_partial_success_response(self, successful_data: List[Any], errors: List[Dict[str, Any]], context: str = "data_processing") -> APIResponse:
        """
        Create a response for partial success (some data succeeded, some failed)
        """
        metadata = {
            "total_processed": len(successful_data) + len(errors),
            "successful_count": len(successful_data),
            "failed_count": len(errors),
            "context": context
        }
        
        # Add error summary to metadata
        if errors:
            error_summary = self._create_error_summary(errors)
            metadata["error_summary"] = error_summary
        
        return self.create_safe_api_response(
            data=successful_data,
            errors=errors,
            metadata=metadata
        )

    def _create_error_summary(self, errors: List[Dict[str, Any]]) -> str:
        """Create a summary of errors for metadata"""
        if not errors:
            return "No errors"
        
        error_counts = {}
        for error_group in errors:
            for error in error_group.get("errors", []):
                field = error.get("field", "unknown")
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

    def log_data_quality_issues(self, errors: List[Dict[str, Any]], context: str = "unknown"):
        """Log data quality issues for monitoring and alerting"""
        for error_group in errors:
            for error in error_group.get("errors", []):
                if error.get("type") == "error":
                    logger.error(f"Data quality issue in {context}: {error.get('field')} - {error.get('message')}")
                else:
                    logger.warning(f"Data quality warning in {context}: {error.get('field')} - {error.get('message')}")
