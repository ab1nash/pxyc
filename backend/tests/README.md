# API Testing with Mock Requests

This directory contains industry-standard API connection tests using **pytest** and **httpx** for the Pxyc Behavioral Health RCM Platform.

## Industry Standards Used

- **pytest**: The most popular Python testing framework
- **httpx**: Modern async HTTP client for testing
- **pytest-mock**: For mocking external dependencies
- **pytest-cov**: For code coverage reporting
- **factory-boy**: For generating test data
- **faker**: For realistic fake data generation

## Test Structure

```
tests/
├── conftest.py                    # Pytest configuration and fixtures
├── test_api_connection.py         # Unit tests with mocks
├── test_live_api.py               # Integration tests against live API
├── test_tenant_isolation.py       # Tenant/clinic isolation tests
├── test_error_handling.py         # Error handling tests
├── test_patient_pre_auths.py      # Patient pre-authorization tests
├── test_scheduler_*.py            # Scheduler tests
└── README.md                     # This file
```

## Running Tests

### Unit Tests (with mocks)
```bash
# Run all unit tests
./run_tests.sh --level unit

# Run specific test file
pytest tests/test_api_connection.py -v

# Run with coverage
pytest tests/test_api_connection.py --cov=app --cov-report=html
```

### Live API Tests (integration)
```bash
# Run live API tests (requires running server)
./run_tests.sh --level integration

# Run specific live test
pytest tests/test_live_api.py -v
```

### All Tests
```bash
# Run all tests
pytest tests/ -v

# Run only API tests
pytest tests/ -v -m api

# Run only database tests
pytest tests/ -v -m database

# Run only auth tests
pytest tests/ -v -m auth

# Run tenant isolation tests specifically
pytest tests/test_tenant_isolation.py -v
```

## Test Categories

### Unit Tests (`test_api_connection.py`)
- **TestAPIConnection**: Basic connectivity and endpoint existence
- **TestAPIMocking**: Tests with mocked external dependencies
- **TestAPIErrorHandling**: Error handling and edge cases

### Integration Tests (`test_live_api.py`)
- **TestLiveAPIConnection**: Tests against running API server
- Real HTTP requests to verify actual functionality
- Performance testing with concurrent requests

### Tenant Isolation Tests (`test_tenant_isolation.py`) ⭐ NEW
- **TestTenantIsolation**: Verifies one-database-per-tenant architecture
  - `test_user_isolation_between_clinics`: Users cannot cross clinic boundaries
  - `test_patient_isolation_between_clinics`: Patients cannot cross clinic boundaries
  - `test_list_users_only_returns_clinic_users`: List operations are scoped correctly
- Critical for HIPAA compliance and data isolation
- Verifies auth context properly routes to correct clinic database

## Mocking Strategy

### External Services
```python
@patch('app.core.ai_core.ai_interface.GeminiAI')
def test_ai_service_mocking(self, mock_gemini, client):
    mock_gemini_instance = Mock()
    mock_gemini_instance.generate_content.return_value = "Mock AI response"
    mock_gemini.return_value = mock_gemini_instance
```

### Database Operations
```python
@patch('app.database.get_db')
def test_database_mocking(self, mock_get_db, client):
    mock_session = Mock()
    mock_get_db.return_value = mock_session
```

### Test Data
```python
@pytest.fixture
def mock_patient_data():
    return {
        "demographics": {...},
        "insurance": {...}
    }
```

## Test Markers

- `@pytest.mark.api`: API-related tests
- `@pytest.mark.unit`: Unit tests
- `@pytest.mark.integration`: Integration tests
- `@pytest.mark.slow`: Slow-running tests
- `@pytest.mark.auth`: Authentication/authorization tests
- `@pytest.mark.database`: Database-related tests

## Coverage

Tests aim for 80%+ code coverage. Run with:
```bash
pytest --cov=app --cov-report=html
```

## Best Practices

1. **Isolation**: Each test is independent
2. **Mocking**: External dependencies are mocked
3. **Data**: Use fixtures for consistent test data
4. **Assertions**: Clear, specific assertions
5. **Error Testing**: Test both success and failure cases
6. **Performance**: Include basic performance tests

## Continuous Integration

These tests are designed to run in CI/CD pipelines:
- Fast unit tests for quick feedback
- Integration tests for full functionality verification
- Coverage reporting for code quality metrics
