# Backend Tests Directory Structure

This directory contains all backend tests organized in a hierarchical structure for better readability and maintainability.

## Directory Structure

```
tests/
├── unit/                      # Unit tests (Level 2)
│   ├── api/                   # API unit tests
│   ├── core/                  # Core logic unit tests
│   ├── services/              # Service unit tests
│   └── test_gate.py           # Unit tests gate
│
├── integration/               # Integration tests (Level 2)
│   ├── test_ai_sanity.py      # AI services integration tests
│   └── test_gate.py           # Integration tests gate
│
├── e2e/                       # End-to-end tests (Level 2)
│   └── test_gate.py           # E2E tests gate
│
├── fhir/                      # FHIR/DaVinci specific tests
│   ├── builders/              # FHIR builder tests
│   ├── fixtures/              # Test fixtures
│   └── test_*.py              # FHIR service tests
│
├── runners/                   # Legacy test runner scripts
│   ├── run_claim_tests.py
│   ├── run_davinci_tests.py
│   ├── run_live_tests.py
│   ├── run_pre_auth_tests.py
│   ├── run_safe_harbor_tests.py
│   └── run_scheduler_tests.py
│
├── helpers/                   # Verification and helper scripts
│   ├── sanity_check_davinci.py
│   ├── verify_fhir_tables.py
│   └── verify_tenant_isolation.py
│
├── databases/                 # Test database files
│   ├── test_claim_e2e.db
│   ├── test_live.db
│   └── test_multi_session.db
│
├── conftest.py                # Pytest configuration and fixtures
├── test_*.py                  # Root level test files
└── README.md                  # Testing documentation
```

## Running Tests

### Using the hierarchical test runner (recommended)

```bash
# Run all tests with 80% coverage threshold
./run_tests.sh

# Run specific test level
./run_tests.sh --level unit
./run_tests.sh --level integration
./run_tests.sh --level e2e

# Run with different coverage thresholds
./run_tests.sh --coverage 85    # Beta release
./run_tests.sh --coverage 100   # Production release

# Skip gate tests
./run_tests.sh --skip-gates
```

### Using pytest directly

```bash
# Run all tests
pytest tests/

# Run by test level
pytest tests/unit/
pytest tests/integration/
pytest tests/e2e/

# Run by marker
pytest -m unit
pytest -m integration
pytest -m e2e
pytest -m gate_l0

# Run specific test file
pytest tests/test_api_connection.py -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

### Using legacy runners

```bash
# These are kept for backward compatibility
python tests/runners/run_claim_tests.py
python tests/runners/run_davinci_tests.py
python tests/runners/run_scheduler_tests.py
```

### Using helper scripts

```bash
# Verify FHIR tables
python tests/helpers/verify_fhir_tables.py

# Verify tenant isolation
python tests/helpers/verify_tenant_isolation.py

# Sanity check DaVinci
python tests/helpers/sanity_check_davinci.py
```

## Test Markers

- `@pytest.mark.gate` - Gate tests (must pass before child tests)
- `@pytest.mark.gate_l0` - Level 0 gate (root health check)
- `@pytest.mark.gate_l1` - Level 1 gate (category health check)
- `@pytest.mark.gate_l2` - Level 2 gate (subcategory health check)
- `@pytest.mark.unit` - Unit tests
- `@pytest.mark.integration` - Integration tests
- `@pytest.mark.e2e` - End-to-end tests
- `@pytest.mark.api` - API tests
- `@pytest.mark.slow` - Slow tests
- `@pytest.mark.auth` - Authentication tests
- `@pytest.mark.database` - Database tests

## Test Organization Principles

1. **Unit tests**: Test individual functions/classes in isolation
2. **Integration tests**: Test interactions between components
3. **E2E tests**: Test complete workflows
4. **Gate tests**: Fast health checks that run before full test suites
5. **Helper scripts**: Verification and debugging tools

## Coverage Thresholds

- **Development**: 80% coverage
- **Beta/Main**: 85% coverage
- **Production**: 100% coverage

## CI/CD Integration

Tests are automatically run in CI pipelines:
- Gate tests run first for fast feedback
- Unit and integration tests run in parallel
- E2E tests run on main/prod branches only
- Coverage reports are generated and uploaded

See `.github/workflows/` for CI configuration.

