# Hierarchical Test System Documentation

## Overview

The Pxyc project implements a **3-level hierarchical gate test system** designed to provide fast feedback and efficient test execution. This system reduces test time and cost while maintaining high quality standards.

## Architecture

### Test Hierarchy Levels

```
Level 0: Root Gate Tests (L0)
├─ Purpose: System-wide health check
├─ Duration: ~5 seconds
├─ Location: tests/test_gate.py
└─ Checks:
   ├─ Python environment
   ├─ Core imports
   ├─ App initialization
   ├─ Database connectivity
   └─ Basic API health

Level 1: Category Gate Tests (L1)
├─ Purpose: Category-specific health checks
├─ Duration: ~30 seconds
├─ Categories:
│  ├─ Unit Tests (tests/unit/test_gate.py)
│  │  └─ Checks: Models, services, schemas, validation
│  ├─ Integration Tests (tests/integration/test_gate.py)
│  │  └─ Checks: API endpoints, CRUD operations, error handling
│  └─ E2E Tests (tests/e2e/test_gate.py)
│     └─ Checks: Complete workflows, data persistence

Level 2: Subcategory Gate Tests (L2)
├─ Purpose: Module-specific health checks
├─ Duration: ~15 seconds per subcategory
└─ Subcategories:
   ├─ Services (tests/unit/services/test_gate.py)
   ├─ API (tests/unit/api/test_gate.py)
   └─ Core (tests/unit/core/test_gate.py)
```

## How It Works

### Gate Test Philosophy

**Gate tests are heuristic checks** that determine whether child tests should run:

1. **Fast Execution**: Gate tests run in seconds, not minutes
2. **Early Failure**: Fail fast when fundamental issues exist
3. **Cost Efficient**: Skip expensive tests when gates fail
4. **Clear Feedback**: Immediate indication of what's broken

### Execution Flow

```bash
┌─────────────────────────────────────┐
│  Level 0: Root Gate                 │
│  (System Health)                    │
└──────────────┬──────────────────────┘
               │ PASS
               ▼
┌─────────────────────────────────────┐
│  Level 1: Category Gates            │
│  (Unit/Integration/E2E)             │
└──────────────┬──────────────────────┘
               │ PASS
               ▼
┌─────────────────────────────────────┐
│  Level 2: Subcategory Gates         │
│  (Services/API/Core)                │
└──────────────┬──────────────────────┘
               │ PASS
               ▼
┌─────────────────────────────────────┐
│  Full Test Suite                    │
│  (All Tests)                        │
└─────────────────────────────────────┘

If any gate FAILS → Skip child tests
```

## Backend Testing

### Directory Structure

```
backend/tests/
├── test_gate.py                    # Level 0 gate
├── unit/
│   ├── test_gate.py               # Level 1 unit gate
│   ├── services/
│   │   ├── test_gate.py          # Level 2 services gate
│   │   └── test_*.py             # Service tests
│   ├── api/
│   │   ├── test_gate.py          # Level 2 API gate
│   │   └── test_*.py             # API tests
│   └── core/
│       ├── test_gate.py          # Level 2 core gate
│       └── test_*.py             # Core tests
├── integration/
│   ├── test_gate.py               # Level 1 integration gate
│   └── test_*.py                  # Integration tests
├── e2e/
│   ├── test_gate.py               # Level 1 E2E gate
│   └── test_*.py                  # E2E tests
└── fhir/
    └── test_*.py                  # FHIR tests
```

### Pytest Markers

```python
@pytest.mark.gate         # Identifies gate tests
@pytest.mark.gate_l0      # Level 0 gate
@pytest.mark.gate_l1      # Level 1 gate
@pytest.mark.gate_l2      # Level 2 gate
@pytest.mark.unit         # Unit tests
@pytest.mark.integration  # Integration tests
@pytest.mark.e2e          # E2E tests
@pytest.mark.smoke        # Smoke tests
```

### Running Backend Tests

```bash
# Quick gate check (fastest)
pytest -m gate_l0

# Run with specific coverage threshold
./run_tests.sh --coverage 80   # Development
./run_tests.sh --coverage 85   # Beta release
./run_tests.sh --coverage 100  # Production release

# Run specific test levels
./run_tests.sh --level unit
./run_tests.sh --level integration
./run_tests.sh --level e2e
./run_tests.sh --level all

# Skip gates (not recommended)
./run_tests.sh --skip-gates --level all
```

## Frontend Testing

### Directory Structure

```
frontend/tests/
├── gate.spec.js              # Level 0 gate
├── e2e/
│   ├── gate.spec.js         # Level 1 E2E gate
│   ├── smoke/
│   │   ├── gate.spec.js    # Level 2 smoke gate
│   │   └── *.spec.js       # Smoke tests
│   └── *.spec.js            # E2E tests
├── integration/
│   └── *.spec.js            # Integration tests
└── unit/
    └── *.test.js            # Unit tests
```

### Playwright Projects

```javascript
// Gate test projects (run first)
gate-l0          // Root gate test
gate-l1-e2e      // E2E gate test
gate-l2-smoke    // Smoke gate test

// Main test projects (depend on gates)
chromium         // Chrome tests
firefox          // Firefox tests
webkit           // Safari tests
mobile-chrome    // Mobile Chrome tests
mobile-safari    // Mobile Safari tests
```

### Running Frontend Tests

```bash
# Quick gate check (fastest - ~10s)
./run_tests.sh

# Gates + smoke tests (~1min)
./run_tests.sh --level smoke

# Full E2E suite (~5min)
./run_tests.sh --level e2e

# All browsers (~15min)
./run_tests.sh --level all --browsers all

# Run in headed mode (visible browser)
./run_tests.sh --level smoke --headed
```

## Coverage Thresholds

### Three-Tier System

| Threshold | Purpose | Use Case |
|-----------|---------|----------|
| **80%** | Development | Active development, minimum standard |
| **85%** | Beta Release | Pre-production validation |
| **100%** | Production | Production deployment |

### Implementation

Backend tests enforce coverage thresholds via pytest:

```bash
# Development (80%)
pytest --cov-fail-under=80

# Beta (85%)
pytest --cov-fail-under=85

# Production (100%)
pytest --cov-fail-under=100
```

### Coverage Reports

Tests generate multiple coverage report formats:

```
backend/
├── coverage.json          # JSON format for CI/CD
├── htmlcov/              # HTML reports (human-readable)
│   └── index.html
└── .coverage             # Coverage database
```

## Best Practices

### Writing Gate Tests

**DO:**
- ✅ Keep gate tests fast (< 5s per level)
- ✅ Test fundamental functionality only
- ✅ Use clear, descriptive test names
- ✅ Fail early with helpful error messages
- ✅ Test imports and initialization

**DON'T:**
- ❌ Include complex business logic
- ❌ Make external API calls
- ❌ Use real databases (use in-memory)
- ❌ Test edge cases (save for full tests)
- ❌ Run long-running operations

### Example Gate Test

```python
@pytest.mark.gate
@pytest.mark.gate_l0
def test_app_initialization():
    """Verify FastAPI app can be initialized"""
    try:
        from app.main import app
        assert app is not None
        assert hasattr(app, 'routes')
        assert len(app.routes) > 0
    except Exception as e:
        pytest.fail(f"Failed to initialize app: {e}")
```

### When to Add Gate Tests

Add gate tests when:
- Creating new test categories
- Adding new modules or services
- Establishing new test hierarchies
- Tests frequently fail due to setup issues

### CI/CD Integration

```yaml
# Example GitHub Actions workflow
- name: Run Gate Tests
  run: |
    pytest -m gate_l0 --tb=short
    if [ $? -ne 0 ]; then
      echo "Gate tests failed - skipping full suite"
      exit 1
    fi

- name: Run Full Test Suite
  run: |
    ./run_tests.sh --coverage 85
```

## Performance Metrics

### Time Savings

| Test Level | Traditional | With Gates | Savings |
|------------|-------------|------------|---------|
| Quick Check | 5 min | 5 sec | **99%** |
| Unit Tests | 5 min | 30 sec + 2 min | **50%** |
| Full Suite | 15 min | 1 min + 10 min | **27%** |

### Cost Savings

On CI/CD systems (e.g., GitHub Actions):
- **Traditional**: $0.50 per run (15 min × $2/hour)
- **With Gates**: $0.18 per run (5.5 min × $2/hour)
- **Savings**: 64% cost reduction

## Troubleshooting

### Gate Test Failures

**Issue**: Gate test fails but specific tests pass

**Solution**: Gate tests check fundamentals. Fix the root cause:
```bash
# Check what gate failed
pytest -m gate_l0 -v

# Fix the issue (usually imports or config)
# Then run specific tests
pytest tests/unit/test_specific.py
```

### Skipping Gates

**Issue**: Need to run tests despite gate failure

**Solution**: Use `--skip-gates` flag:
```bash
./run_tests.sh --skip-gates --level unit
```

**Warning**: Only use during debugging. Fix gate issues properly.

### Coverage Below Threshold

**Issue**: Tests pass but coverage fails

**Solution**: 
```bash
# Generate coverage report
pytest --cov=app --cov-report=html

# Open htmlcov/index.html to see uncovered lines
# Add tests for uncovered code
```

## Migration Guide

### Migrating Existing Tests

1. **Identify test categories** (unit, integration, e2e)
2. **Move tests to appropriate directories**
3. **Add pytest markers** to existing tests
4. **Create gate tests** for each category
5. **Update CI/CD** to use new test runner

### Example Migration

```bash
# Before
tests/
└── test_everything.py

# After
tests/
├── test_gate.py                 # NEW: Level 0 gate
├── unit/
│   ├── test_gate.py            # NEW: Level 1 gate
│   └── test_everything.py      # MOVED: Existing tests
├── integration/
│   └── test_gate.py            # NEW: Level 1 gate
└── e2e/
    └── test_gate.py            # NEW: Level 1 gate
```

## Additional Resources

- [pytest markers documentation](https://docs.pytest.org/en/stable/mark.html)
- [Playwright test projects](https://playwright.dev/docs/test-projects)
- [Coverage.py documentation](https://coverage.readthedocs.io/)

## Support

For questions or issues with the test hierarchy:
1. Check this documentation
2. Review existing gate tests for examples
3. Contact the development team

