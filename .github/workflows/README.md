# CI/CD Pipeline Documentation

This directory contains GitHub Actions workflows for the Pxyc project's continuous integration and deployment pipeline.

## Workflows Overview

### 1. **CI Pipeline** (`ci.yml`)
**Trigger**: Push to `main`/`develop`, Pull Requests to `main`/`develop`

**Purpose**: Comprehensive testing and validation of all code changes

**Jobs**:
- **Backend Tests**: Unit, integration, API, and database tests
- **Frontend Unit Tests**: React component and utility tests
- **Integration Tests**: Full-stack testing with running services
- **Security & Quality**: Code quality checks and security scanning
- **Build Check**: Ensures both backend and frontend build successfully
- **Performance Tests**: Load testing and performance validation (main branch only)

### 2. **E2E Tests** (`e2e-tests.yml`)
**Trigger**: Changes to frontend/backend code, Pull Requests, Manual

**Purpose**: End-to-end testing with Playwright

**Features**:
- Starts both backend and frontend servers
- Runs comprehensive E2E test suite
- Uploads test reports, videos, and screenshots
- Handles service startup and health checks

### 3. **Security Scan** (`security.yml`)
**Trigger**: Push to `main`/`develop`, Pull Requests, Weekly schedule, Manual

**Purpose**: Security vulnerability scanning and code analysis

**Tools**:
- **Python**: Bandit, Safety, Semgrep
- **Node.js**: NPM Audit, Snyk
- **PR Comments**: Automatic security findings on pull requests

### 4. **Code Quality** (`code-quality.yml`)
**Trigger**: Push to `main`/`develop`, Pull Requests, Manual

**Purpose**: Code formatting, linting, and quality checks

**Checks**:
- **Python**: Black, isort, Flake8, MyPy
- **Frontend**: ESLint, Prettier
- **Code Analysis**: TODO/FIXME detection, console.log checks

### 5. **Performance Tests** (`performance.yml`)
**Trigger**: Push to `main`, Pull Requests to `main`, Weekly schedule, Manual

**Purpose**: Performance and load testing

**Tests**:
- API response time validation
- Concurrent request handling
- Load testing with increasing concurrency
- Frontend performance validation

### 6. **Dependency Update** (`dependency-update.yml`)
**Trigger**: Weekly schedule, Manual

**Purpose**: Automated dependency update checking

**Features**:
- Checks for outdated Python and Node.js packages
- Security vulnerability scanning
- Automatic issue creation for major updates
- Dependency report generation

## Test Coverage

### Backend Tests
- **Unit Tests**: Individual function and class testing
- **Integration Tests**: Service layer and database integration
- **API Tests**: HTTP endpoint testing with TestClient
- **Database Tests**: Data persistence and query testing
- **Live API Tests**: Real HTTP requests against running server

### Frontend Tests
- **Unit Tests**: React component testing with Testing Library
- **E2E Tests**: Full user journey testing with Playwright
- **Integration Tests**: API integration and data flow testing

### Test Markers
The backend uses pytest markers for test categorization:
- `@pytest.mark.unit`: Unit tests
- `@pytest.mark.integration`: Integration tests
- `@pytest.mark.api`: API tests
- `@pytest.mark.database`: Database tests
- `@pytest.mark.slow`: Slow-running tests

## Environment Variables

### Required Environment Variables
- `PYTHON_VERSION`: Python version (default: 3.10)
- `NODE_VERSION`: Node.js version (default: 18)
- `BACKEND_PORT`: Backend server port (default: 8001)
- `FRONTEND_PORT`: Frontend server port (default: 3001)

### Optional Environment Variables
- `DATABASE_URL`: Database connection string
- `DEBUG`: Enable debug mode
- `REACT_APP_*`: Frontend environment variables

## Artifacts

The workflows generate several artifacts:
- **Test Reports**: Coverage reports, test results
- **Security Reports**: Vulnerability scans, audit results
- **Performance Reports**: Load test results, response time metrics
- **E2E Artifacts**: Screenshots, videos, test reports
- **Dependency Reports**: Update recommendations, security findings

## Workflow Dependencies

```mermaid
graph TD
    A[Code Push/PR] --> B[CI Pipeline]
    B --> C[Backend Tests]
    B --> D[Frontend Unit Tests]
    B --> E[Security & Quality]
    B --> F[Build Check]
    C --> G[Integration Tests]
    D --> G
    G --> H[Performance Tests]
    
    I[E2E Tests] --> J[Full Stack Testing]
    K[Security Scan] --> L[Vulnerability Reports]
    M[Code Quality] --> N[Formatting & Linting]
    O[Dependency Update] --> P[Update Recommendations]
```

## Running Tests Locally

### Backend Tests
```bash
cd backend
pip install -r requirements.txt
pytest tests/ -v
```

### Frontend Tests
```bash
cd frontend
npm install
npm test
npm run test:e2e
```

### Full Integration
```bash
# Terminal 1: Start backend
cd backend
python -m uvicorn main:app --reload --port 8001

# Terminal 2: Start frontend
cd frontend
npm start

# Terminal 3: Run E2E tests
cd frontend
npm run test:e2e
```

## Troubleshooting

### Common Issues

1. **Port Conflicts**: Ensure ports 8001 and 3001 are available
2. **Database Issues**: Check SQLite file permissions and paths
3. **Node Version**: Ensure Node.js 18+ is installed
4. **Python Dependencies**: Verify all requirements are installed
5. **Service Startup**: Check logs for startup errors

### Debug Mode

Enable debug mode by setting environment variables:
```bash
export DEBUG=True
export CI=true
```

## Best Practices

1. **Test Coverage**: Maintain >80% code coverage
2. **Fast Feedback**: Keep unit tests under 5 minutes
3. **Reliable Tests**: Avoid flaky tests with proper waits
4. **Security First**: Address security findings immediately
5. **Code Quality**: Fix linting issues before merging
6. **Performance**: Monitor response times and resource usage

## Monitoring

- **Workflow Status**: Check GitHub Actions tab
- **Test Results**: Review test reports and artifacts
- **Security Alerts**: Monitor security scan results
- **Performance Metrics**: Track response times and load capacity
- **Dependency Updates**: Review weekly dependency reports

## Contributing

When adding new tests or modifying workflows:
1. Test locally first
2. Update documentation
3. Consider impact on CI time
4. Ensure proper error handling
5. Add appropriate test markers
