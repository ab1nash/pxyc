"""
Data Validation and Transformation Utilities
Handles graceful degradation when data corruption occurs
"""
import logging
from typing import Any, Dict, List, Optional, Union, Tuple
from datetime import datetime
from pydantic import ValidationError, BaseModel
from pydantic_core import ValidationError as CoreValidationError

logger = logging.getLogger(__name__)


class DataValidationError(Exception):
    """Custom exception for data validation errors"""
    def __init__(self, message: str, field: str = None, original_value: Any = None):
        self.message = message
        self.field = field
        self.original_value = original_value
        super().__init__(message)


class DataTransformationResult:
    """Result of data transformation with error tracking"""
    def __init__(self, data: Any, errors: List[Dict[str, Any]] = None, warnings: List[Dict[str, Any]] = None):
        self.data = data
        self.errors = errors or []
        self.warnings = warnings or []
        self.has_errors = len(self.errors) > 0
        self.has_warnings = len(self.warnings) > 0

    def add_error(self, field: str, message: str, original_value: Any = None):
        """Add an error to the result"""
        self.errors.append({
            "field": field,
            "message": message,
            "original_value": original_value,
            "timestamp": datetime.utcnow().isoformat()
        })
        self.has_errors = True

    def add_warning(self, field: str, message: str, original_value: Any = None):
        """Add a warning to the result"""
        self.warnings.append({
            "field": field,
            "message": message,
            "original_value": original_value,
            "timestamp": datetime.utcnow().isoformat()
        })
        self.has_warnings = True


class DataValidator:
    """Robust data validation and transformation utility"""
    
    @staticmethod
    def safe_extract_string_list(value: Any, field_name: str = "field") -> Tuple[List[str], List[Dict[str, Any]]]:
        """
        Safely extract string list from various data formats
        Handles cases where JSON contains objects instead of strings
        """
        errors = []
        
        if value is None:
            return [], []
        
        if isinstance(value, str):
            return [value], []
        
        if isinstance(value, list):
            result = []
            for i, item in enumerate(value):
                if isinstance(item, str):
                    result.append(item)
                elif isinstance(item, dict):
                    # Try to extract string from common object formats
                    if 'code' in item:
                        result.append(str(item['code']))
                        errors.append({
                            "field": f"{field_name}[{i}]",
                            "message": f"Extracted code from object: {item}",
                            "original_value": item,
                            "type": "warning"
                        })
                    elif 'value' in item:
                        result.append(str(item['value']))
                        errors.append({
                            "field": f"{field_name}[{i}]",
                            "message": f"Extracted value from object: {item}",
                            "original_value": item,
                            "type": "warning"
                        })
                    else:
                        # Try to convert the whole object to string
                        result.append(str(item))
                        errors.append({
                            "field": f"{field_name}[{i}]",
                            "message": f"Converted object to string: {item}",
                            "original_value": item,
                            "type": "warning"
                        })
                else:
                    result.append(str(item))
                    errors.append({
                        "field": f"{field_name}[{i}]",
                        "message": f"Converted {type(item).__name__} to string: {item}",
                        "original_value": item,
                        "type": "warning"
                    })
            return result, errors
        
        # Try to convert to string
        try:
            return [str(value)], []
        except Exception as e:
            errors.append({
                "field": field_name,
                "message": f"Failed to convert {type(value).__name__} to string: {str(e)}",
                "original_value": value,
                "type": "error"
            })
            return [], errors

    @staticmethod
    def safe_extract_string(value: Any, field_name: str = "field", default: str = "") -> Tuple[str, List[Dict[str, Any]]]:
        """Safely extract string from various data formats"""
        errors = []
        
        if value is None:
            return default, []
        
        if isinstance(value, str):
            return value, []
        
        if isinstance(value, dict):
            # Try common string fields
            for key in ['name', 'value', 'code', 'description', 'text']:
                if key in value and isinstance(value[key], str):
                    errors.append({
                        "field": field_name,
                        "message": f"Extracted string from object field '{key}': {value[key]}",
                        "original_value": value,
                        "type": "warning"
                    })
                    return value[key], errors
        
        # Try to convert to string
        try:
            return str(value), []
        except Exception as e:
            errors.append({
                "field": field_name,
                "message": f"Failed to convert {type(value).__name__} to string: {str(e)}",
                "original_value": value,
                "type": "error"
            })
            return default, errors

    @staticmethod
    def safe_extract_int(value: Any, field_name: str = "field", default: int = 0) -> Tuple[int, List[Dict[str, Any]]]:
        """Safely extract integer from various data formats"""
        errors = []
        
        if value is None:
            return default, []
        
        if isinstance(value, int):
            return value, []
        
        if isinstance(value, str):
            try:
                return int(value), []
            except ValueError:
                errors.append({
                    "field": field_name,
                    "message": f"Failed to convert string '{value}' to integer",
                    "original_value": value,
                    "type": "error"
                })
                return default, errors
        
        if isinstance(value, dict):
            # Try common numeric fields
            for key in ['value', 'count', 'number', 'id']:
                if key in value and isinstance(value[key], (int, str)):
                    try:
                        return int(value[key]), []
                    except ValueError:
                        continue
        
        errors.append({
            "field": field_name,
            "message": f"Failed to convert {type(value).__name__} to integer: {value}",
            "original_value": value,
            "type": "error"
        })
        return default, errors

    @staticmethod
    def safe_extract_bool(value: Any, field_name: str = "field", default: bool = False) -> Tuple[bool, List[Dict[str, Any]]]:
        """Safely extract boolean from various data formats"""
        errors = []
        
        if value is None:
            return default, []
        
        if isinstance(value, bool):
            return value, []
        
        if isinstance(value, str):
            if value.lower() in ['true', '1', 'yes', 'on']:
                return True, []
            elif value.lower() in ['false', '0', 'no', 'off']:
                return False, []
            else:
                errors.append({
                    "field": field_name,
                    "message": f"Failed to convert string '{value}' to boolean",
                    "original_value": value,
                    "type": "error"
                })
                return default, errors
        
        if isinstance(value, int):
            return bool(value), []
        
        errors.append({
            "field": field_name,
            "message": f"Failed to convert {type(value).__name__} to boolean: {value}",
            "original_value": value,
            "type": "error"
        })
        return default, errors

    @staticmethod
    def safe_extract_datetime(value: Any, field_name: str = "field") -> Tuple[Optional[datetime], List[Dict[str, Any]]]:
        """Safely extract datetime from various data formats"""
        errors = []
        
        if value is None:
            return None, []
        
        if isinstance(value, datetime):
            return value, []
        
        if isinstance(value, str):
            try:
                # Try ISO format first
                return datetime.fromisoformat(value.replace('Z', '+00:00')), []
            except ValueError:
                try:
                    # Try common formats
                    for fmt in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%d', '%m/%d/%Y']:
                        try:
                            return datetime.strptime(value, fmt), []
                        except ValueError:
                            continue
                except Exception:
                    pass
        
        errors.append({
            "field": field_name,
            "message": f"Failed to convert {type(value).__name__} to datetime: {value}",
            "original_value": value,
            "type": "error"
        })
        return None, errors

    @staticmethod
    def safe_create_pydantic_model(model_class: type, data: Dict[str, Any], context: str = "unknown") -> DataTransformationResult:
        """
        Safely create a Pydantic model with graceful error handling
        Returns the model with default values for failed fields
        """
        result = DataTransformationResult(data={})
        errors = []
        warnings = []
        
        # Get model fields and their types
        model_fields = model_class.__fields__ if hasattr(model_class, '__fields__') else model_class.model_fields
        
        # Prepare data with safe extraction
        safe_data = {}
        
        for field_name, field_info in model_fields.items():
            original_value = data.get(field_name)
            
            if original_value is None:
                # Use default value if available
                if hasattr(field_info, 'default') and field_info.default is not None:
                    safe_data[field_name] = field_info.default
                elif hasattr(field_info, 'default_factory') and field_info.default_factory is not None:
                    safe_data[field_name] = field_info.default_factory()
                continue
            
            # Get field type
            field_type = field_info.annotation if hasattr(field_info, 'annotation') else field_info.type_
            
            # Handle different field types
            if field_type == str or (hasattr(field_type, '__origin__') and field_type.__origin__ is Union and str in field_type.__args__):
                value, field_errors = DataValidator.safe_extract_string(original_value, field_name)
                safe_data[field_name] = value
                errors.extend(field_errors)
                
            elif field_type == int or (hasattr(field_type, '__origin__') and field_type.__origin__ is Union and int in field_type.__args__):
                value, field_errors = DataValidator.safe_extract_int(original_value, field_name)
                safe_data[field_name] = value
                errors.extend(field_errors)
                
            elif field_type == bool or (hasattr(field_type, '__origin__') and field_type.__origin__ is Union and bool in field_type.__args__):
                value, field_errors = DataValidator.safe_extract_bool(original_value, field_name)
                safe_data[field_name] = value
                errors.extend(field_errors)
                
            elif field_type == datetime or (hasattr(field_type, '__origin__') and field_type.__origin__ is Union and datetime in field_type.__args__):
                value, field_errors = DataValidator.safe_extract_datetime(original_value, field_name)
                safe_data[field_name] = value
                errors.extend(field_errors)
                
            elif (hasattr(field_type, '__origin__') and field_type.__origin__ is list and 
                  len(field_type.__args__) > 0 and field_type.__args__[0] == str):
                # List[str] type
                value, field_errors = DataValidator.safe_extract_string_list(original_value, field_name)
                safe_data[field_name] = value
                errors.extend(field_errors)
                
            else:
                # For other types, try to use as-is or convert to string
                try:
                    safe_data[field_name] = original_value
                except Exception as e:
                    safe_data[field_name] = str(original_value)
                    errors.append({
                        "field": field_name,
                        "message": f"Used string conversion for {type(original_value).__name__}: {str(e)}",
                        "original_value": original_value,
                        "type": "warning"
                    })
        
        # Try to create the model
        try:
            model_instance = model_class(**safe_data)
            result.data = model_instance
        except ValidationError as e:
            # Log the validation error
            logger.error(f"Pydantic validation failed for {context}: {e}")
            
            # Try to create with minimal required fields
            try:
                minimal_data = {k: v for k, v in safe_data.items() if v is not None}
                model_instance = model_class(**minimal_data)
                result.data = model_instance
                errors.append({
                    "field": "model_creation",
                    "message": f"Created model with minimal data due to validation errors",
                    "original_value": safe_data,
                    "type": "warning"
                })
            except Exception as e2:
                logger.error(f"Failed to create minimal model for {context}: {e2}")
                # Create a mock model with default values
                result.data = None
                errors.append({
                    "field": "model_creation",
                    "message": f"Failed to create model: {str(e2)}",
                    "original_value": safe_data,
                    "type": "error"
                })
        except Exception as e:
            logger.error(f"Unexpected error creating model for {context}: {e}")
            result.data = None
            errors.append({
                "field": "model_creation",
                "message": f"Unexpected error: {str(e)}",
                "original_value": safe_data,
                "type": "error"
            })
        
        # Categorize errors and warnings
        for error in errors:
            if error.get("type") == "error":
                result.add_error(error["field"], error["message"], error["original_value"])
            else:
                result.add_warning(error["field"], error["message"], error["original_value"])
        
        return result

    @staticmethod
    def safe_batch_create_models(model_class: type, data_list: List[Dict[str, Any]], context: str = "unknown") -> Tuple[List[Any], List[Dict[str, Any]]]:
        """
        Safely create multiple Pydantic models with error tracking
        Returns successful models and errors for failed ones
        """
        successful_models = []
        all_errors = []
        
        for i, data in enumerate(data_list):
            result = DataValidator.safe_create_pydantic_model(model_class, data, f"{context}[{i}]")
            
            if result.data is not None:
                successful_models.append(result.data)
            
            if result.has_errors or result.has_warnings:
                all_errors.append({
                    "index": i,
                    "data": data,
                    "errors": result.errors,
                    "warnings": result.warnings
                })
        
        return successful_models, all_errors
