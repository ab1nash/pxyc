# Scheduler API Tests

This document describes the comprehensive test suite for the Scheduler API functionality.

## Test Files

### 1. `test_scheduler_integration.py`
**Integration tests** that test the scheduler functionality with the database but without requiring a full HTTP server.

**Features tested:**
- Date parsing with time components (00:00:00 for start, 23:59:59 for end)
- Session creation, reading, updating, and deletion
- Date range queries
- Session validation
- Pre-authorization info integration

**Run with:**
```bash
python -m pytest tests/test_scheduler_integration.py -v
```

### 2. `test_scheduler_e2e.py`
**End-to-end tests** that test the complete scheduler API through HTTP requests.

**Features tested:**
- Appointment CRUD operations
- Schedule retrieval with date ranges
- Date-only parameter handling (automatically adds time components)
- Datetime parameter handling
- Doctor filtering
- Error handling and validation
- Performance testing
- Response structure validation

**Run with:**
```bash
# Requires API server running on localhost:8001
python -m pytest tests/test_scheduler_e2e.py -v
```

## Test Runners

### 1. `tests/runners/run_scheduler_tests.py`
Comprehensive test runner for all scheduler tests.

**Usage:**
```bash
# Run all scheduler tests (integration + e2e)
python tests/runners/run_scheduler_tests.py

# Run only performance tests
python tests/runners/run_scheduler_tests.py performance
```

**Features:**
- Runs integration tests first (faster, no server required)
- Runs end-to-end tests (requires API server)
- Provides clear feedback on test results
- Includes code coverage reporting

### 2. Updated `run_live_tests.py`
Now includes scheduler end-to-end tests in the main test suite.

## Key Test Scenarios

### Date/Time Handling Tests
- **Date-only parameters**: `start_date=2024-02-15` becomes `2024-02-15T00:00:00`
- **Date-only parameters**: `end_date=2024-02-15` becomes `2024-02-15T23:59:59`
- **Datetime parameters**: `start_date=2024-02-15T10:30:00` remains unchanged
- **Full day coverage**: Ensures appointments at 08:00 and 17:30 are both found when querying by date

### Appointment Management Tests
- Create appointments with various configurations
- Update appointment details
- Delete appointments
- Retrieve appointments by ID
- Filter appointments by doctor
- Handle validation errors

### Schedule Query Tests
- Query by specific date range
- Query by single date (full day)
- Query with doctor filter
- Verify response structure
- Test performance with multiple requests

### Error Handling Tests
- Invalid appointment data
- Non-existent appointments
- Validation errors
- 404 responses for missing resources

## Test Data

Tests use a dedicated test database (`test_scheduler.db`) and create test patients and doctors as needed. All test data is cleaned up after test completion.

## Dependencies

- `pytest` - Test framework
- `requests` - HTTP client for e2e tests
- `sqlalchemy` - Database ORM
- `fastapi` - Web framework
- `pytest-cov` - Code coverage

## Running Tests

### Prerequisites
1. Install dependencies: `pip install -r requirements.txt`
2. For e2e tests: Start API server: `python main.py`

### Quick Start
```bash
# Run all scheduler tests
cd backend
python tests/runners/run_scheduler_tests.py

# Run only integration tests (no server required)
python -m pytest tests/test_scheduler_integration.py -v

# Run only e2e tests (server required)
python -m pytest tests/test_scheduler_e2e.py -v
```

### Test Markers
- `@pytest.mark.api` - API tests
- `@pytest.mark.performance` - Performance tests

### Coverage
Integration tests include code coverage reporting for the scheduler module:
```bash
python -m pytest tests/test_scheduler_integration.py --cov=app.api.scheduler --cov-report=term-missing
```

## Test Results

Tests provide detailed output including:
- Test execution status
- Error messages and stack traces
- Code coverage information
- Performance metrics
- Cleanup confirmation

## Continuous Integration

These tests are designed to run in CI/CD pipelines:
- Integration tests run without external dependencies
- E2E tests can be run with a test server
- Performance tests are marked separately for optional execution
- All tests include proper cleanup and error handling
