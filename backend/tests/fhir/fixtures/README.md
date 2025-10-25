# FHIR Test Fixtures

This directory contains sample data fixtures for testing FHIR resource builders and Da Vinci workflows.

## Files

- **sample_patient.json** - Sample patient demographics and insurance information
- **sample_session.json** - Sample therapy session with assessment and diagnosis
- **sample_provider.json** - Sample healthcare provider with NPI
- **sample_organization.json** - Sample clinic/organization with NPI and Tax ID
- **sample_payer.json** - Sample insurance payer with FHIR endpoints

## Usage

These fixtures can be loaded in tests using:

```python
import json
from pathlib import Path

def load_fixture(filename):
    fixture_path = Path(__file__).parent / "fixtures" / filename
    with open(fixture_path) as f:
        return json.load(f)

# Example
patient_data = load_fixture("sample_patient.json")
```

## Data Characteristics

- All data is synthetic and does not represent real patients
- NPIs are test values (not real provider identifiers)
- Addresses and contact information are fictional
- Payer endpoints point to test servers

## Updates

When adding new fixtures:
1. Ensure all required fields are present
2. Use realistic but synthetic values
3. Document any special characteristics
4. Update this README

