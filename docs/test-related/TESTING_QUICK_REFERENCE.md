# Testing Quick Reference

## 🚀 Quick Start

### Run All Tests (Fastest)
```bash
./test.sh                    # Gates + all tests (80% coverage)
```

### Beta Release Check
```bash
./test.sh --coverage 85      # 85% coverage threshold
```

### Production Release Check
```bash
./test.sh --coverage 100     # 100% coverage required
```

## 📊 Coverage Thresholds

| Threshold | Badge | Status | Use Case |
|-----------|-------|--------|----------|
| 80% | ⚠️ | Development | Minimum for active development |
| 85% | ✅ | Beta Ready | Required before beta deployment |
| 100% | 🎯 | Production | Required for production release |

## 🎯 Backend Tests

### Quick Commands
```bash
cd backend

# Default (80% coverage)
./run_tests.sh

# Beta release (85%)
./run_tests.sh --coverage 85

# Production (100%)
./run_tests.sh --coverage 100

# Specific test levels
./run_tests.sh --level unit
./run_tests.sh --level integration
./run_tests.sh --level e2e

# Skip gates (debugging)
./run_tests.sh --skip-gates --level all
```

### Test Markers
```bash
# Run only gate tests
pytest -m gate

# Run level 0 gates
pytest -m gate_l0

# Run level 1 gates
pytest -m gate_l1

# Run unit tests
pytest -m unit

# Run integration tests
pytest -m integration

# Run E2E tests
pytest -m e2e
```

## 🌐 Frontend Tests

### Quick Commands
```bash
cd frontend

# Gates only (fastest - ~10s)
./run_tests.sh

# Gates + smoke tests (~1min)
./run_tests.sh --level smoke

# Full E2E suite (~5min)
./run_tests.sh --level e2e

# All browsers (~15min)
./run_tests.sh --level all --browsers all

# Headed mode (visible browser)
./run_tests.sh --level smoke --headed
```

### Playwright Projects
```bash
# Run specific gate level
npx playwright test --project=gate-l0
npx playwright test --project=gate-l1-e2e
npx playwright test --project=gate-l2-smoke

# Run specific browser
npx playwright test --project=chromium
npx playwright test --project=firefox
npx playwright test --project=webkit
```

## 🔧 Unified Test Runner

### From Project Root
```bash
# Run everything
./test.sh

# Backend only
./test.sh --backend-only

# Frontend only
./test.sh --frontend-only

# With coverage threshold
./test.sh --coverage 85

# Specific level
./test.sh --level unit
```

## 📁 Test Structure

### Backend
```
backend/tests/
├── test_gate.py              # L0: Root gate
├── unit/
│   ├── test_gate.py         # L1: Unit gate
│   ├── services/
│   │   ├── test_gate.py    # L2: Services gate
│   │   └── test_*.py
│   ├── api/
│   │   ├── test_gate.py    # L2: API gate
│   │   └── test_*.py
│   └── core/
│       ├── test_gate.py    # L2: Core gate
│       └── test_*.py
├── integration/
│   ├── test_gate.py         # L1: Integration gate
│   └── test_*.py
└── e2e/
    ├── test_gate.py         # L1: E2E gate
    └── test_*.py
```

### Frontend
```
frontend/tests/
├── gate.spec.js              # L0: Root gate
├── e2e/
│   ├── gate.spec.js         # L1: E2E gate
│   ├── smoke/
│   │   ├── gate.spec.js    # L2: Smoke gate
│   │   └── *.spec.js
│   └── *.spec.js
└── unit/
    └── *.test.js
```

## ⚡ Performance

### Time Comparison

| Test Type | Duration | Command |
|-----------|----------|---------|
| Gates Only | ~15s | `./test.sh --frontend-only` |
| Unit Tests | ~2min | `./test.sh --level unit` |
| Full Suite | ~10min | `./test.sh` |
| All Browsers | ~30min | `cd frontend && ./run_tests.sh --level all --browsers all` |

## 🐛 Troubleshooting

### Gate Test Fails
```bash
# Identify which gate failed
pytest -m gate_l0 -v

# Fix the root issue, then continue
./run_tests.sh
```

### Coverage Below Threshold
```bash
# Generate detailed report
cd backend
pytest --cov=app --cov-report=html

# Open htmlcov/index.html to see what's missing
# Add tests for uncovered code
```

### Frontend Test Fails
```bash
# Run with visible browser
cd frontend
./run_tests.sh --level e2e --headed

# Debug specific test
npx playwright test path/to/test.spec.js --debug
```

## 📖 Full Documentation

- [Test Hierarchy Documentation](docs/TEST_HIERARCHY.md)
- [Backend Tests README](backend/tests/README.md)
- [Frontend Tests README](frontend/tests/README.md)

## 🎓 Best Practices

### Before Committing
```bash
# Run quick gate check
./test.sh --backend-only

# If gates pass, run full suite
./test.sh
```

### Before Beta Release
```bash
# Ensure 85% coverage
./test.sh --coverage 85
```

### Before Production
```bash
# Ensure 100% coverage
./test.sh --coverage 100
```

### CI/CD Integration
```yaml
# Fast feedback
- run: ./test.sh --backend-only --level unit

# Full validation
- run: ./test.sh --coverage 85
```

## 💡 Tips

1. **Run gates first** - They're fast and catch most issues
2. **Use appropriate coverage** - Don't require 100% for development
3. **Test incrementally** - Unit → Integration → E2E
4. **Watch for patterns** - If gates fail often, fix the root cause
5. **Use --headed for debugging** - See what's happening in browser tests

## 🆘 Need Help?

1. Check [TEST_HIERARCHY.md](docs/TEST_HIERARCHY.md)
2. Run with `--help` flag: `./test.sh --help`
3. Review existing gate tests for examples
4. Contact development team

