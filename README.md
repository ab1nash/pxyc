# Turtle RCM - Behavioral Health RCM Platform

[![Deploy Pxyc to GCP](https://github.com/ab1nash/pxyc/actions/workflows/deploy.yml/badge.svg?branch=prod)](https://github.com/ab1nash/pxyc/actions/workflows/deploy.yml)
[![CI Pipeline](https://github.com/ab1nash/pxyc/workflows/CI%20Pipeline/badge.svg)](https://github.com/ab1nash/pxyc/actions/workflows/ci.yml)
[![E2E Tests](https://github.com/ab1nash/pxyc/workflows/E2E%20Tests/badge.svg)](https://github.com/ab1nash/pxyc/actions/workflows/e2e-tests.yml)
[![Security Scan](https://github.com/ab1nash/pxyc/workflows/Security%20Scan/badge.svg)](https://github.com/ab1nash/pxyc/actions/workflows/security.yml)
[![Code Quality](https://github.com/ab1nash/pxyc/workflows/Code%20Quality/badge.svg)](https://github.com/ab1nash/pxyc/actions/workflows/code-quality.yml)
[![FHIR R4](https://img.shields.io/badge/FHIR-R4-blue.svg)](http://hl7.org/fhir/R4/)
[![Da Vinci Compliant](https://img.shields.io/badge/Da%20Vinci-PAS%20%7C%20CRD%20%7C%20DTR-green.svg)](https://confluence.hl7.org/display/DVP/Da+Vinci+Project+Home)

A comprehensive Revenue Cycle Management (RCM) platform specifically designed for behavioral health providers, built with Python FastAPI backend and React frontend. **FHIR R4 compliant with full support for HL7 Da Vinci Prior Authorization (PAS), Coverage Requirements Discovery (CRD), and Documentation Templates & Rules (DTR) workflows.**

## Overview

Turtle RCM addresses four critical operational challenges in behavioral health RCM:

1. **Session-aware CPT coding** - Automated CPT code selection based on session duration
2. **Pre-authorization tracking** - Monitoring and alerting for required pre-auth renewals  
3. **State-specific rules and regulations** - Managing state/payer-specific modifiers and codes
4. **Medical denials and appeals** - Predictive claim success and correction suggestions

### HL7 FHIR & Da Vinci Compliance

Turtle RCM implements **HL7 FHIR R4** standards and **Da Vinci HREX Implementation Guides** for seamless payer integration:

- **Prior Authorization Support (PAS)** - Automated X12 278 submissions via FHIR API
- **Coverage Requirements Discovery (CRD)** - Real-time payer requirements during care planning
- **Documentation Templates & Rules (DTR)** - Dynamic questionnaires for prior auth documentation

**📚 Documentation:**
- [Quick Start Guide](docs/davinci-pas/START_HERE.md) - Get started with Da Vinci in 9 steps
- [Setup Checklist](docs/davinci-pas/QUICK_START_CHECKLIST.md) - Detailed configuration guide
- [FHIR Testing](docs/davinci-pas/DAVINCI_SETUP_GUIDE.md) - Test against Da Vinci reference servers
- [API Reference](docs/consume-guides/DA_VINCI_QUICK_REFERENCE.md) - Complete API documentation

## Architecture

### Backend (Python)
- **Framework**: FastAPI with async support
- **Database**: PostgreSQL with SQLAlchemy ORM
- **AI Integration**: Google Gemini API for medical coding and rule extraction
- **Authentication**: JWT with role-based access control
- **Architecture**: Modular design with clear separation of concerns

### Frontend (React)
- **Framework**: React 18 with TypeScript
- **UI Library**: Material-UI for healthcare-appropriate components
- **State Management**: Redux Toolkit
- **Routing**: React Router v6

## Project Structure

```
pxyc/
├── backend/                    # Python FastAPI backend
│   ├── app/
│   │   ├── core/              # Core business logic
│   │   │   ├── data_core/     # Data abstraction layer
│   │   │   ├── app_core/      # Application logic interfaces
│   │   │   └── ai_core/       # AI platform definitions
│   │   ├── impl/              # Implementations
│   │   │   ├── data_impl/     # Data storage implementations
│   │   │   ├── app_impl/      # Module implementations
│   │   │   └── ai_impl/       # AI business logic
│   │   ├── modules/           # Business modules
│   │   │   ├── intake/        # Patient intake
│   │   │   ├── scheduler/     # Appointment scheduling
│   │   │   ├── medical_coding/ # Clinical documentation
│   │   │   ├── claims_engine/ # Claims processing
│   │   │   └── geo_rule_engine/ # State-specific rules
│   │   ├── models/            # Database models
│   │   ├── api/               # REST API endpoints
│   │   └── services/          # External service integrations
│   └── requirements.txt
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── components/        # Reusable UI components
│   │   ├── pages/             # Page components
│   │   ├── services/          # API services
│   │   ├── store/             # Redux store
│   │   └── types/             # TypeScript type definitions
│   └── package.json
└── docs/                      # Documentation
```

## Key Features

### Phase 1 MVP
- **Patient Management**: Complete patient intake and demographic capture
- **Appointment Scheduling**: Basic scheduling with pre-authorization alerts
- **Clinical Documentation**: Form-based clinical note entry with session tracking
- **Claims Generation**: Automated CPT code suggestion and claim creation
- **State Rules Engine**: One-time data fetch for medical codes and state-specific rules

### AI Integration
- **Medical Code Extraction**: Automated CPT/DSM/ICD code extraction from clinical notes
- **Modifier Suggestions**: AI-powered modifier recommendations based on session data
- **Pre-auth Analysis**: Automated pre-authorization requirement analysis
- **State Rule Extraction**: Web scraping and rule extraction for state-specific requirements
- **Claim Validation**: Automated claim compliance checking

## Getting Started

### Prerequisites
- Python 3.8+
- Node.js 16+
- PostgreSQL 12+ (production) or SQLite (local dev)
- Google Gemini API key

### Phase 2: Multi-Clinic Architecture

Turtle RCM implements **one database per clinic** for HIPAA-compliant data isolation. Each clinic has its own isolated database with no possibility of cross-clinic data access.

**Quick Start for Local Development:**
```bash
cd backend
python init_db.py --clinic all
```

For complete setup instructions, deployment, and configuration options, see:
📖 **[Multi-Clinic Setup Guide](docs/MULTI_CLINIC_SETUP.md)**

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp env.example .env
# Edit .env with your configuration
```

5. Run the application:
```bash
python main.py
```

The API will be available at `http://localhost:8001`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The application will be available at `http://localhost:3001`

## API Documentation

Once the backend is running, visit `http://localhost:8001/docs` for interactive API documentation.

## Testing

### 🎯 Test Coverage Status

| Component | Coverage | Status | Threshold |
|-----------|----------|--------|-----------|
| **Backend** | ![Coverage](https://img.shields.io/badge/coverage-80%25-yellow) | ⚠️ Development | 80%+ |
| **Frontend** | ![Coverage](https://img.shields.io/badge/coverage-tracking-blue) | 🔄 Tracked | N/A |
| **Beta Release** | ![Target](https://img.shields.io/badge/target-85%25-orange) | 🎯 Beta Ready | 85%+ |
| **Production** | ![Target](https://img.shields.io/badge/target-100%25-red) | 🚀 Production | 100% |

### 📊 Hierarchical Test Structure

The project uses a **3-level hierarchical gate system** for efficient testing:

```
Level 0 (Root)          ← Fast health check (~5s)
├── Level 1 (Category)  ← Unit/Integration/E2E gates (~30s)
│   ├── Unit Tests
│   │   ├── Level 2 (Subcategory) ← Services/API/Core gates
│   │   │   ├── Services Tests
│   │   │   ├── API Tests
│   │   │   └── Core Tests
│   ├── Integration Tests
│   └── E2E Tests
│       └── Level 2 (Smoke) ← Critical path tests
```

**Benefits:**
- ⚡ Fast feedback: Gate tests run in seconds
- 🎯 Targeted testing: Run only relevant test suites  
- 💰 Cost efficient: Skip unnecessary tests when gates fail
- 🔄 CI/CD optimized: Hierarchical execution in pipelines

### 🚀 Quick Test Commands

```bash
# From project root - Unified test runner
./test.sh                           # Run all tests (80% coverage)
./test.sh --coverage 85             # Beta release check
./test.sh --coverage 100            # Production release check
./test.sh --backend-only            # Backend tests only
./test.sh --frontend-only           # Frontend tests only

# Backend - Run with coverage thresholds
cd backend
./run_tests.sh                      # Default (80% coverage)
./run_tests.sh --coverage 85        # Beta release (85% coverage)
./run_tests.sh --coverage 100       # Production (100% coverage)
./run_tests.sh --level unit         # Unit tests only
./run_tests.sh --skip-gates         # Skip gate tests

# Frontend - Hierarchical E2E testing
cd frontend
./run_tests.sh                      # Gates only (fastest)
./run_tests.sh --level smoke        # Gates + smoke tests
./run_tests.sh --level e2e          # Full E2E suite
./run_tests.sh --level all --browsers all  # All browsers

# Traditional pytest/playwright (still supported)
cd backend && pytest
cd frontend && npm test
```

📚 **[Complete Testing Reference Guide](TESTING_QUICK_REFERENCE.md)** - Comprehensive testing commands and tips

### 📈 Coverage Thresholds Explained

- **80% (Development)**: Minimum for active development
- **85% (Beta Release)**: Required before beta deployment
- **100% (Production)**: Required for production releases

Run tests with specific thresholds:
```bash
./backend/run_tests.sh --coverage 85   # Beta-ready check
./backend/run_tests.sh --coverage 100  # Production-ready check
```

## CI/CD Pipeline

This project includes a comprehensive CI/CD pipeline with the following workflows:

### 🚀 **CI Pipeline** (`ci.yml`)
- **Backend Tests**: Unit, integration, API, and database tests
- **Frontend Tests**: React component and utility tests  
- **Integration Tests**: Full-stack testing with running services
- **Security & Quality**: Code quality checks and security scanning
- **Build Check**: Ensures both backend and frontend build successfully
- **Performance Tests**: Load testing and performance validation

### 🧪 **E2E Tests** (`e2e-tests.yml`)
- End-to-end testing with Playwright
- Full user journey testing
- Screenshot and video capture on failures

### 🔒 **Security Scan** (`security.yml`)
- Automated security vulnerability scanning
- Dependency security checks
- Code security analysis with Bandit, Safety, and Semgrep

### 📊 **Code Quality** (`code-quality.yml`)
- Code formatting checks (Black, Prettier)
- Linting (Flake8, ESLint)
- Type checking (MyPy)
- Code analysis and best practices

### ⚡ **Performance Tests** (`performance.yml`)
- API response time validation
- Load testing with concurrent requests
- Performance regression detection

### 🔄 **Dependency Update** (`dependency-update.yml`)
- Weekly automated dependency checking
- Security vulnerability monitoring
- Update recommendations

### Running Tests Locally

```bash
# Test CI setup
./scripts/test-ci-setup.sh

# Run all tests
./run-all-tests.sh

# Individual test suites
cd backend && pytest tests/ -v
cd frontend && npm test
./scripts/run-e2e-tests.sh
```

## Utility Scripts

All utility scripts are located in the `scripts/` directory and should be run from the project root.

### Development & Testing

**`test-ci-setup.sh`** - Verify CI/CD prerequisites and environment setup
```bash
./scripts/test-ci-setup.sh
```

**`test_db_connection.py`** - Test database connection strings (with password masking)
```bash
python scripts/test_db_connection.py
```

**`test_database.py`** - Test database setup and basic functionality
```bash
python scripts/test_database.py
```

**`stop_backend.sh`** - Stop all running backend processes
```bash
./scripts/stop_backend.sh
```

### Frontend Scripts

**`run-e2e-tests.sh`** - Run Playwright E2E tests
```bash
./scripts/run-e2e-tests.sh              # Headless mode
./scripts/run-e2e-tests.sh --headed     # With visible browser
./scripts/run-e2e-tests.sh --ui         # UI mode
./scripts/run-e2e-tests.sh --debug      # Debug mode
```

**`setup-frontend-env.sh`** - Setup frontend environment variables
```bash
./scripts/setup-frontend-env.sh
```

### Deployment & Infrastructure

**`check_cloudrun_config.sh`** - Check Cloud Run service configuration
```bash
./scripts/check_cloudrun_config.sh
```

**`setup_load_balancer.sh`** - Setup Google Cloud Load Balancer
```bash
./scripts/setup_load_balancer.sh
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the full test suite locally: `./run-all-tests.sh`
6. Ensure all CI checks pass
7. Submit a pull request

### Development Workflow

1. **Before coding**: Run `./scripts/test-ci-setup.sh` to verify your environment
2. **During development**: Run relevant tests frequently
3. **Before committing**: Run `./run-all-tests.sh` to ensure everything passes
4. **After pushing**: Monitor GitHub Actions for CI results
5. **For PRs**: All CI checks must pass before merging

## License

This project is proprietary software. All rights reserved.

## Support

For support and questions, please contact the development team.
