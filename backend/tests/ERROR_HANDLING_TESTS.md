# Error Handling Test Suite

## Overview

This test suite validates the robust error handling system implemented for the Pxyc backend. The tests ensure that the system gracefully handles data corruption and provides partial success responses instead of complete failures.

## Test Structure

### 1. DataValidator Tests (`TestDataValidator`)
Tests the core data validation and transformation utilities:

- **String List Extraction**: Tests handling of corrupted JSON data where objects are stored instead of strings
- **String Extraction**: Tests safe extraction of strings from various data types
- **Type Conversion**: Tests safe conversion of integers, booleans, and datetimes
- **Error Handling**: Tests graceful handling of invalid data types

**Key Test Cases:**
- `test_safe_extract_string_list_with_objects`: Verifies extraction of codes from `{"code": "11", "description": "Depression"}` objects
- `test_safe_extract_string_with_object`: Tests extraction of string values from nested objects
- `test_safe_extract_int_with_invalid_string`: Tests fallback behavior for invalid data

### 2. Response Wrapper Tests (`TestResponseWrapper`)
Tests the API response formatting and error reporting:

- **Success Responses**: Tests successful API responses with data
- **Error Responses**: Tests error responses with detailed error information
- **Partial Success**: Tests responses that succeed with warnings
- **Response Builder**: Tests the fluent API for building responses

**Key Test Cases:**
- `test_api_response_partial_success`: Verifies partial success responses include both data and warnings
- `test_response_builder`: Tests the fluent API for constructing responses

### 3. Safe Data Service Tests (`TestSafeDataService`)
Tests the high-level data transformation service:

- **Valid Data**: Tests processing of clean, valid data
- **Corrupted Data**: Tests handling of corrupted data with graceful degradation
- **Model Creation**: Tests safe creation of Pydantic models
- **Partial Failures**: Tests scenarios where some records succeed and others fail

**Key Test Cases:**
- `test_safe_transform_session_data_corrupted`: Verifies transformation of corrupted session data
- `test_safe_create_response_models_partial_failure`: Tests handling of mixed success/failure scenarios

### 4. API Endpoint Tests (`TestAPIEndpoints`)
Tests the actual API endpoints with error handling:

- **Sessions API**: Tests the sessions endpoint with corrupted data
- **Claims API**: Tests the claims endpoint with various error scenarios
- **Empty Results**: Tests handling of empty result sets
- **Invalid Parameters**: Tests handling of invalid input parameters

**Key Test Cases:**
- `test_list_sessions_with_corrupted_data`: Verifies the sessions API handles corrupted DSM codes gracefully
- `test_list_claims_invalid_status`: Tests error handling for invalid status parameters

### 5. Data Corruption Scenarios (`TestDataCorruptionScenarios`)
Tests various edge cases and corruption scenarios:

- **Mixed Data Types**: Tests handling of mixed data types in list fields
- **Deeply Nested Objects**: Tests extraction from complex nested structures
- **Circular References**: Tests graceful handling of circular references
- **Unicode Characters**: Tests handling of special characters and unicode

**Key Test Cases:**
- `test_mixed_data_types_in_list`: Verifies handling of `["string", {"code": "11"}, 123, None]`
- `test_circular_reference_handling`: Tests graceful handling of circular references

## Test Coverage

The test suite covers:

✅ **Data Validation**: All data type extraction methods  
✅ **Error Handling**: Graceful degradation scenarios  
✅ **API Responses**: Success, error, and partial success responses  
✅ **Data Transformation**: Session and claim data processing  
✅ **Edge Cases**: Unicode, circular references, deeply nested objects  
✅ **Integration**: End-to-end API endpoint testing  

## Running the Tests

```bash
# Run all error handling tests
cd /home/bisco/github/pxyc/backend
python -m pytest tests/test_error_handling.py -v

# Run specific test class
python -m pytest tests/test_error_handling.py::TestDataValidator -v

# Run with coverage
python -m pytest tests/test_error_handling.py --cov=app.core.data_core
```

## Test Data Examples

### Corrupted DSM Codes
```python
# Input (corrupted)
dsm_codes = [{"code": "11", "description": "Depression", "id": 123}]

# Expected Output (extracted)
dsm_codes = ["11"]  # With warning logged
```

### Mixed Data Types
```python
# Input (mixed types)
data = ["valid_string", {"code": "11"}, 123, None, ["nested", "list"]]

# Expected Output (converted)
data = ["valid_string", "11", "123", "None", "['nested', 'list']"]  # With warnings
```

### Partial Success Response
```json
{
  "success": true,
  "data": [{"id": "session_1", "dsm_codes": ["11"]}],
  "errors": [],
  "warnings": [
    {
      "field": "dsm_codes[0]",
      "message": "Extracted code from object: {'code': '11'}",
      "original_value": {"code": "11"},
      "timestamp": "2025-09-21T21:54:08.975019"
    }
  ],
  "metadata": {
    "total_processed": 2,
    "successful_count": 1,
    "failed_count": 1
  }
}
```

## Assertions and Validations

The tests validate:

1. **Data Integrity**: Corrupted data is safely transformed without losing information
2. **Error Reporting**: Detailed error information is provided for debugging
3. **Graceful Degradation**: Partial success is returned instead of complete failure
4. **Logging**: Data corruption issues are properly logged for monitoring
5. **API Consistency**: All endpoints follow the same error handling pattern

## Mocking Strategy

The tests use comprehensive mocking to isolate the error handling logic:

- **Database Sessions**: Mocked to avoid database dependencies
- **Service Classes**: Mocked to control data input
- **External Dependencies**: All external calls are mocked
- **Async Functions**: Properly handled with `@pytest.mark.asyncio`

## Performance Considerations

The tests are designed to be fast and reliable:

- **No Database I/O**: All database operations are mocked
- **Minimal Setup**: Tests use minimal test data
- **Isolated Tests**: Each test is independent and can run in parallel
- **Fast Execution**: Complete test suite runs in under 1 second

## Maintenance

When adding new error handling features:

1. **Add Test Cases**: Create tests for new error scenarios
2. **Update Mocks**: Ensure mocks reflect new data structures
3. **Validate Assertions**: Ensure assertions match expected behavior
4. **Document Changes**: Update this document with new test cases

## Integration with CI/CD

These tests should be run:

- **Pre-commit**: Before any code changes are committed
- **Pull Requests**: As part of the PR validation process
- **Deployment**: Before deploying to production
- **Monitoring**: As part of data quality monitoring

The test suite ensures that the error handling system is robust, reliable, and maintains data integrity even in the face of corruption.
