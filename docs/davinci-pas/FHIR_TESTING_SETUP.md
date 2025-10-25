# FHIR Testing Setup Guide

## Overview

This document describes the FHIR testing infrastructure for implementing Da Vinci Burden Reduction Implementation Guides (CRD, DTR, PAS) in the Pxyc platform.

**Last Updated:** October 25, 2025  
**Phase:** Phase 0 - Foundation & Environment Setup  
**Status:** ✅ Complete

---

## Directory Structure

```
backend/
├── app/
│   └── fhir/                          # FHIR implementation
│       ├── __init__.py
│       ├── builders/                  # FHIR resource builders
│       │   └── __init__.py
│       ├── validators/                # Resource validators
│       │   └── __init__.py
│       └── utils/                     # Helper utilities
│           └── __init__.py
│
└── tests/
    └── fhir/                          # FHIR tests
        ├── __init__.py
        ├── test_fhir_environment.py   # Environment validation tests
        ├── builders/                  # Builder tests
        │   └── __init__.py
        ├── integration/               # Integration tests
        │   └── __init__.py
        └── fixtures/                  # Test data
            ├── README.md
            ├── sample_patient.json
            ├── sample_session.json
            ├── sample_provider.json
            ├── sample_organization.json
            └── sample_payer.json
```

---

## Installation

### 1. Install FHIR Libraries

The FHIR libraries have been added to `requirements.txt`:

```bash
cd backend
pip install -r requirements.txt
```

**Key Library:**
- `fhir.resources==7.1.0` - Pydantic-based FHIR R4 models with validation

### 2. Verify Installation

Run the environment validation tests:

```bash
cd backend
pytest tests/fhir/test_fhir_environment.py -v
```

Expected output:
```
tests/fhir/test_fhir_environment.py::TestFHIREnvironment::test_fhir_library_import PASSED
tests/fhir/test_fhir_environment.py::TestFHIREnvironment::test_fixtures_exist PASSED
tests/fhir/test_fhir_environment.py::TestFHIREnvironment::test_load_patient_fixture PASSED
...
```

---

## Test Fixtures

### Available Fixtures

All fixtures are located in `tests/fhir/fixtures/`:

| Fixture | Description | Key Fields |
|---------|-------------|------------|
| `sample_patient.json` | Patient demographics & insurance | id, demographics, insurance, pre_auths |
| `sample_session.json` | Therapy session data | id, patient_id, assessment, diagnosis, cpt_code |
| `sample_provider.json` | Healthcare provider | provider_id, npi, first_name, last_name |
| `sample_organization.json` | Clinic/organization | organization_id, npi, tax_id, address |
| `sample_payer.json` | Insurance payer with FHIR endpoints | payer_id, payer_fhir_endpoint_* |

### Loading Fixtures in Tests

```python
import json
from pathlib import Path

def load_fixture(filename: str) -> dict:
    """Load a test fixture from the fixtures directory"""
    fixture_path = Path(__file__).parent / "fixtures" / filename
    with open(fixture_path) as f:
        return json.load(f)

# Usage
patient_data = load_fixture("sample_patient.json")
```

### Fixture Characteristics

- **All data is synthetic** - No real patient information
- **NPIs are test values** - Not real provider identifiers (1234567890, 9876543210)
- **Payer endpoints are mock** - Point to test servers (test-payer.example.com)
- **ICD-10 codes are valid** - Real diagnostic codes for testing (F41.1)
- **CPT codes are valid** - Real procedure codes for behavioral health (90834)

---

## Writing FHIR Tests

### Test-Driven Development (TDD) Approach

All FHIR development follows TDD:

1. **RED** - Write a failing test
2. **GREEN** - Write minimal code to pass
3. **REFACTOR** - Clean up while keeping tests passing

### Example Test Structure

```python
import pytest
from fhir.resources.patient import Patient
from app.fhir.builders.patient_builder import PatientBuilder

class TestPatientBuilder:
    """Test FHIR Patient resource builder"""
    
    def test_build_patient_from_pxyc_data(self, load_fixture):
        """Test building FHIR Patient from Pxyc patient data"""
        # Arrange
        pxyc_patient = load_fixture("sample_patient.json")
        builder = PatientBuilder()
        
        # Act
        fhir_patient = builder.build(pxyc_patient)
        
        # Assert
        assert fhir_patient.resource_type == "Patient"
        assert fhir_patient.id == "test-patient-001"
        assert fhir_patient.name[0].family == "Doe"
        assert fhir_patient.name[0].given[0] == "John"
        assert fhir_patient.birthDate == "1985-06-15"
        assert fhir_patient.gender == "male"
        
        # Validate against FHIR schema
        fhir_patient.dict()  # Should not raise ValidationError
```

### Test Categories

1. **Environment Tests** (`test_fhir_environment.py`)
   - Library imports
   - Fixture loading
   - Basic resource creation

2. **Builder Tests** (`builders/test_*_builder.py`)
   - Resource construction from Pxyc data
   - Field mappings
   - FHIR validation

3. **Integration Tests** (`integration/test_*.py`)
   - End-to-end workflows
   - API interactions
   - Da Vinci RI testing

---

## FHIR Resource Validation

The `fhir.resources` library provides automatic validation:

```python
from fhir.resources.patient import Patient
from pydantic import ValidationError

# Valid patient
patient = Patient(
    name=[{"family": "Doe", "given": ["John"]}],
    birthDate="1985-06-15",
    gender="male"
)

# Invalid - will raise ValidationError
try:
    patient = Patient(
        name=[{"family": "Doe"}],
        birthDate="06/15/1985",  # Wrong format
        gender="M"  # Should be: male, female, other, unknown
    )
except ValidationError as e:
    print(f"Validation error: {e}")
```

---

## Next Steps (Phase 1)

After Phase 0 setup is complete:

1. **Create database models** for Organization, Provider, Payer, VisitType, PriorAuthorization
2. **Implement FHIR builders** for core resources (Patient, Practitioner, Organization, etc.)
3. **Write builder tests** following TDD approach
4. **Implement Da Vinci workflows** (CRD, DTR, PAS)

See the full implementation plan in `/ignore-docs/Pxyc_ FHIR Dev Plan.md`

---

## Testing Best Practices

### DO:
- ✅ Write tests before implementation (TDD)
- ✅ Use fixtures for consistent test data
- ✅ Validate FHIR resources against schema
- ✅ Test edge cases and error conditions
- ✅ Keep tests isolated and independent
- ✅ Use descriptive test names

### DON'T:
- ❌ Skip FHIR validation in tests
- ❌ Use production data in tests
- ❌ Test multiple things in one test
- ❌ Rely on test execution order
- ❌ Mock FHIR validation logic

---

## Troubleshooting

### Issue: `ImportError: No module named 'fhir'`

**Solution:** Install requirements
```bash
cd backend
pip install -r requirements.txt
```

### Issue: Fixtures not found

**Solution:** Check your current directory
```python
# Use this helper to load fixtures
fixture_path = Path(__file__).parent / "fixtures" / filename
```

### Issue: ValidationError when creating resources

**Solution:** Check FHIR R4 specification
- Date format: `YYYY-MM-DD`
- Gender codes: `male`, `female`, `other`, `unknown`
- Reference format: `ResourceType/id`

---

## Resources

### FHIR Specifications
- [FHIR R4 Specification](http://hl7.org/fhir/R4/)
- [US Core Implementation Guide](http://hl7.org/fhir/us/core/)

### Da Vinci Implementation Guides
- [Coverage Requirements Discovery (CRD)](http://hl7.org/fhir/us/davinci-crd/)
- [Documentation Templates and Rules (DTR)](http://hl7.org/fhir/us/davinci-dtr/)
- [Prior Authorization Support (PAS)](http://hl7.org/fhir/us/davinci-pas/)

### Python Libraries
- [fhir.resources Documentation](https://pypi.org/project/fhir.resources/)
- [Pydantic Documentation](https://docs.pydantic.dev/)

---

## Contact & Support

For questions about FHIR implementation:
1. Review this documentation
2. Check the FHIR Dev Plan (`/ignore-docs/Pxyc_ FHIR Dev Plan.md`)
3. Run validation tests to verify setup
4. Review FHIR R4 specification for resource details

---

**Document Version:** 1.0  
**Completion Date:** October 25, 2025  
**Next Review:** Before Phase 1 implementation

