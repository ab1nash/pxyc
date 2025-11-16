# Pre-Authorization Tests Documentation

This document describes the comprehensive test suite for the Pre-Authorization functionality in the Pxyc application.

## Overview

The Pre-Authorization test suite covers:
- Backend API endpoints for fetching patients with pre-auths
- Patient service methods for pre-auth management
- Pre-auth categorization logic (expired, expiring, active)
- Frontend dashboard pre-auth calculations and display
- Edge cases and error handling

## Test Files

### Backend Tests

#### 1. `test_patient_pre_auths.py`
Tests the core functionality of fetching patients with pre-authorizations.

**Test Classes:**
- `TestPatientPreAuths`: Tests the `get_patients_with_pre_auths()` method
- `TestPreAuthCategorization`: Tests pre-auth categorization logic
- `TestPatientPreAuthAPI`: Tests API endpoints

**Key Test Cases:**
- ✅ Fetching patients with pre-auths included
- ✅ Proper data structure for pre-auths
- ✅ Handling patients with no pre-auths
- ✅ Including inactive pre-auths when requested
- ✅ API endpoint behavior with `include_pre_auths` parameter

#### 2. `test_pre_auth_categorization.py`
Tests the categorization logic for pre-authorizations.

**Key Test Cases:**
- ✅ Categorizing pre-auths by expiry status (expired, expiring, active)
- ✅ Edge cases (exactly 30 days, 0 days, etc.)
- ✅ Severity level assignment for alerts
- ✅ Excluding inactive pre-auths from categorization
- ✅ Date calculation accuracy
- ✅ Large date ranges handling

### Frontend Tests

#### 3. `dashboard-pre-auth.test.js`
Tests the frontend dashboard pre-authorization functionality.

**Key Test Cases:**
- ✅ Displaying correct pre-auth statistics
- ✅ Pre-auth alerts for expired and expiring auths
- ✅ Patient details dialog with pre-auth information
- ✅ Search and pagination functionality
- ✅ Loading and error states
- ✅ Date calculations for expiry

## Running Tests

### Backend Tests

```bash
# Run all pre-auth tests
cd backend
python tests/runners/run_pre_auth_tests.py

# Run specific test
python tests/runners/run_pre_auth_tests.py patient_pre_auths
python tests/runners/run_pre_auth_tests.py pre_auth_categorization

# Run with pytest directly
pytest tests/test_patient_pre_auths.py -v
pytest tests/test_pre_auth_categorization.py -v
```

### Frontend Tests

```bash
# Run dashboard tests
cd frontend
node run_dashboard_tests.js

# Run with Jest directly
npx jest src/tests/dashboard-pre-auth.test.js --verbose
```

## Test Data

### Sample Patients
The tests use mock patient data with various pre-authorization scenarios:

1. **John Doe** - Has 2 pre-auths:
   - AUTH001: Expired (ended 2024-06-30)
   - AUTH002: Active (ends 2025-12-31)

2. **Jane Smith** - Has 1 pre-auth:
   - AUTH003: Expiring soon (ends in 10 days)

3. **Emily Williams** - Has no pre-auths

### Pre-Auth Categories
- **Expired**: End date is in the past
- **Expiring**: End date is within 30 days from today
- **Active**: End date is more than 30 days from today

## Test Coverage

### Backend Coverage
- ✅ Patient service methods
- ✅ API endpoint responses
- ✅ Data serialization
- ✅ Error handling
- ✅ Edge cases

### Frontend Coverage
- ✅ Component rendering
- ✅ State management
- ✅ User interactions
- ✅ Data calculations
- ✅ Error states

## Assertions

### Backend Assertions
- Correct data structure returned
- Proper categorization of pre-auths
- Accurate date calculations
- Error handling for invalid data
- API response format validation

### Frontend Assertions
- Correct display of statistics
- Proper alert generation
- Dialog functionality
- Search and pagination
- Loading states

## Mock Data

The tests use comprehensive mock data that covers:
- Various pre-auth expiry scenarios
- Different patient configurations
- Edge cases for date calculations
- Error conditions

## Continuous Integration

These tests are designed to run in CI/CD pipelines and provide:
- Fast execution
- Reliable results
- Clear failure messages
- Coverage reporting

## Maintenance

When updating pre-auth functionality:
1. Update corresponding test data
2. Add new test cases for new features
3. Update assertions for changed behavior
4. Run tests before committing changes

## Troubleshooting

### Common Issues
1. **Date-related test failures**: Check system time and test data dates
2. **Mock data mismatches**: Ensure test data matches expected structure
3. **API test failures**: Verify database setup and sample data

### Debug Mode
Run tests with verbose output:
```bash
pytest tests/test_patient_pre_auths.py -v -s
npx jest src/tests/dashboard-pre-auth.test.js --verbose --no-coverage
```
