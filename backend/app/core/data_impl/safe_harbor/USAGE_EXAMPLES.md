# Safe Harbor Usage Examples

## Example 1: Basic De-identification

```python
from app.core.data_core.safe_harbor_gateway import SafeHarborGateway

# Initialize gateway
gateway = SafeHarborGateway()

# De-identify a clinical note
response = gateway.deidentify_clinical_note(
    document_id="session_12345",
    tenant_id="clinic_abc",
    assessment="Patient John Smith, 45yo male, presents with anxiety. Lives at 123 Main St, Boston. Contact: 555-123-4567",
    diagnosis="Generalized Anxiety Disorder (GAD)",
    treatment_plan="Start CBT sessions weekly. Follow up in 2 weeks."
)

# Check result
if response.status == "SUCCESS":
    print("De-identified assessment:")
    print(response.sanitized_text_fields["assessment"])
    # Output: "Patient [PATIENT_NAME_1] [PATIENT_NAME_2], [AGE_40S] male, presents with anxiety. 
    #          Lives at [ADDRESS_REDACTED], [CITY_1]. Contact: [PHONE_REDACTED]"
    
    print(f"\nTotal PHI found: {response.metadata['total_phi_found']}")
    print(f"PHI by type: {response.metadata['phi_counts_by_type']}")
else:
    print(f"Error: {response.error_message}")
```

## Example 2: Using with Existing DataAnonymizer

```python
from app.core.ai_core.data_anonymizer import DataAnonymizer

# Initialize with Safe Harbor enabled (default)
anonymizer = DataAnonymizer(use_safe_harbor=True)

# Anonymize session data
session_data = {
    "id": "session_123",
    "clinic_id": "clinic_abc",
    "patient_id": "patient_456",
    "doctor_id": "doctor_789",
    "assessment": "Jane Doe, 32yo, reports depressive symptoms since March 15, 2024",
    "diagnosis": "Major Depressive Disorder",
    "treatment_plan": "Therapy weekly, medication review in 3 weeks"
}

safe_session = anonymizer.anonymize_session_data(
    session_data=session_data,
    user_id="doctor_789",
    clinic_id="clinic_abc"
)

# Patient/doctor IDs removed, text de-identified
print(safe_session["assessment"])
# Output: "[PATIENT_NAME_1] [PATIENT_NAME_2], [AGE_30S], reports depressive symptoms since [2024]"
```

## Example 3: Custom Configuration

```python
from app.core.data_core.safe_harbor_gateway import SafeHarborGateway
from app.core.data_impl.safe_harbor.config.safe_harbor_config import SafeHarborConfig

# Create custom config
config = SafeHarborConfig({
    "enable_heuristics": True,
    "redact_provider_names": False,  # Preserve provider names
    "transformation_overrides": {
        "PATIENT_NAME": "REDACT",  # Redact instead of pseudonymize
        "DATE": "REDACT"            # Remove dates entirely
    }
})

# Initialize with custom config
gateway = SafeHarborGateway(config=config)

response = gateway.deidentify_clinical_note(
    document_id="session_789",
    tenant_id="clinic_abc",
    assessment="Patient Sarah Johnson seen by Dr. Smith on 3/15/2024 for depression"
)

print(response.sanitized_text_fields["assessment"])
# Output: "Patient [PATIENT_NAME_REDACTED] seen by Dr. Smith on [DATE_REDACTED] for depression"
# Note: Dr. Smith preserved (provider whitelist would need to be configured)
```

## Example 4: Direct Service Usage

```python
from app.core.data_impl.safe_harbor import DeidentificationService
from app.core.data_impl.safe_harbor.models import DeidentificationRequest

# Initialize service
service = DeidentificationService()

# Create request with multiple text fields
request = DeidentificationRequest(
    document_id="doc_123",
    tenant_id="clinic_xyz",
    text_fields={
        "assessment": "Mr. Robert Brown, age 67, from Chicago, reports pain",
        "diagnosis": "Chronic back pain",
        "treatment_plan": "Physical therapy 2x/week, follow up April 1st",
        "notes": "Patient's email: rbrown@email.com, phone: 312-555-9876"
    }
)

# De-identify
response = service.deidentify(request)

# Access all de-identified fields
for field_name, sanitized_text in response.sanitized_text_fields.items():
    print(f"\n{field_name}:")
    print(sanitized_text)

# Review transformations
print(f"\n\nTotal transformations: {len(response.transformations)}")
for t in response.transformations[:5]:  # First 5
    print(f"- {t.phi_type} in {t.field_name}: {t.pseudonym}")
```

## Example 5: Error Handling

```python
from app.core.data_core.safe_harbor_gateway import SafeHarborGateway

gateway = SafeHarborGateway()

try:
    response = gateway.deidentify_clinical_note(
        document_id="session_999",
        tenant_id="clinic_abc",
        assessment="Patient data here..."
    )
    
    if response.status == "FAILURE":
        # Fail-closed: Never returns raw data on error
        print(f"De-identification failed: {response.error_message}")
        # Handle gracefully - log, alert, etc.
        # Do NOT proceed with raw data
    else:
        # Safe to use
        safe_text = response.sanitized_text_fields["assessment"]
        # Process with AI...
        
except Exception as e:
    print(f"Unexpected error: {e}")
    # System-level error handling
```

## Example 6: Integration with AI Service

```python
from app.core.data_core.safe_harbor_gateway import SafeHarborGateway
from app.services.ai.cpt_prediction_service import CPTPredictionService

# Initialize both services
safe_harbor = SafeHarborGateway()
ai_service = CPTPredictionService()

def get_cpt_code_suggestion(session_data):
    """
    Get CPT code suggestion with HIPAA-compliant data
    AI never sees raw PHI
    """
    # Step 1: De-identify clinical data
    response = safe_harbor.deidentify_clinical_note(
        document_id=session_data["id"],
        tenant_id=session_data["clinic_id"],
        assessment=session_data.get("assessment", ""),
        diagnosis=session_data.get("diagnosis", ""),
        treatment_plan=session_data.get("treatment_plan", "")
    )
    
    if response.status != "SUCCESS":
        return {"error": "De-identification failed"}
    
    # Step 2: Pass safe data to AI
    safe_data = {
        "assessment": response.sanitized_text_fields.get("assessment", ""),
        "diagnosis": response.sanitized_text_fields.get("diagnosis", ""),
        "treatment_plan": response.sanitized_text_fields.get("treatment_plan", ""),
        "service_type": session_data.get("service_type"),
        "duration": session_data.get("duration")
    }
    
    # Step 3: Get AI suggestion (no PHI involved)
    cpt_suggestion = ai_service.suggest_cpt_code(safe_data)
    
    return cpt_suggestion

# Usage
session = get_session_from_db("session_123")
suggestion = get_cpt_code_suggestion(session)
print(f"Suggested CPT: {suggestion}")
```

## Configuration Options

```python
# Full configuration example
config = {
    # Pipeline settings
    "enable_heuristics": True,                    # Use contextual rules
    "enable_abbreviation_expansion": False,       # Expand clinical abbreviations
    
    # Transformation defaults
    "default_transformation": "PSEUDONYMIZE",     # REDACT, GENERALIZE, PSEUDONYMIZE, PASS_THROUGH
    "transformation_overrides": {
        "PHONE": "REDACT",
        "EMAIL": "REDACT",
        "SSN": "REDACT",
        "DATE": "GENERALIZE",
        "AGE": "GENERALIZE",
        "PATIENT_NAME": "PSEUDONYMIZE",
        "CITY": "PSEUDONYMIZE",
        "MRN": "PSEUDONYMIZE"
    },
    
    # Policy settings
    "redact_provider_names": True,                # False to preserve provider names
    "enable_cross_document_consistency": False,   # Consistent pseudonyms across docs
    
    # Resource paths (optional - uses defaults)
    "gazetteer_path": "/path/to/gazetteers",
    "regex_path": "/path/to/patterns"
}
```

## Testing Your Integration

```python
def test_safe_harbor_integration():
    """Test that PHI is properly removed"""
    from app.core.data_core.safe_harbor_gateway import SafeHarborGateway
    
    gateway = SafeHarborGateway()
    
    # Test with known PHI
    test_text = "Patient John Doe, DOB 1/15/1980, SSN 123-45-6789, phone 555-1234"
    
    response = gateway.deidentify_text_fields(
        document_id="test_001",
        tenant_id="test_clinic",
        text_fields={"test": test_text}
    )
    
    assert response.status == "SUCCESS"
    
    # Verify PHI removed
    result = response.sanitized_text_fields["test"]
    assert "John Doe" not in result
    assert "1/15/1980" not in result
    assert "123-45-6789" not in result
    assert "555-1234" not in result
    
    # Verify structure preserved
    assert "Patient" in result
    assert "[PATIENT_NAME" in result
    assert "[SSN_REDACTED]" in result
    
    print("✓ Safe Harbor integration test passed!")

# Run test
test_safe_harbor_integration()
```

## Testing Your Integration

### Unit Tests

The Safe Harbor module includes comprehensive unit tests covering all components:

```bash
# Run unit tests
cd backend
python -m pytest tests/test_safe_harbor_unit.py -v

# Run with coverage
python -m pytest tests/test_safe_harbor_unit.py --cov=app.core.data_impl.safe_harbor --cov-report=html
```

**Unit Test Coverage:**
- ✅ Model creation and validation
- ✅ Configuration management
- ✅ Gateway interface methods
- ✅ Service error handling
- ✅ Mock-based testing for isolation

### Functional Tests

Functional tests validate end-to-end behavior with real sample data:

```bash
# Run functional tests
python -m pytest tests/test_safe_harbor_functional.py -v
```

**Functional Test Cases:**

1. **Basic PHI Detection** - Names, phones, emails, dates, addresses
2. **Medical Eponyms** - Ensures clinical terms aren't misidentified as names
3. **Complex Contact Info** - Multiple phone formats, addresses, emergency contacts
4. **Financial Identifiers** - SSN, account numbers, insurance IDs, MRNs
5. **Multilingual Content** - Non-English names, accented characters
6. **Edge Cases** - Empty input, malformed data, very long text
7. **Multiple Fields** - Processing multiple text fields simultaneously

### Test Data Examples

The functional tests include realistic clinical scenarios:

```python
# Example 1: Basic PHI
"Patient Sarah Johnson, age 32, from Boston, presents with anxiety. 
Contact: 555-123-4567, email: sarah.johnson@email.com. DOB: 03/15/1992."

# Example 2: Medical Eponyms
"Patient Michael Smith diagnosed with Parkinson's disease, Alzheimer's disease, 
and Down syndrome. Also shows signs of Asperger's syndrome."

# Example 3: Complex Contact Info
"Patient lives at 1234 Main Street, Apt 5B, Boston, MA 02101. 
Emergency contact: Jane Smith at (555) 123-4567 or 555.987.6543. 
Work phone: +1-617-555-0123. Email: jane.smith@company.com."

# Example 4: Financial Identifiers
"Patient Robert Williams has insurance Aetna-123456789. SSN: 123-45-6789. 
Account number: 9876543210. MRN: MRN-2024-001234. Driver's license: D123456789."

# Example 5: Multilingual Names
"Patient María José González (née Rodríguez) presents with anxiety. 
Family history includes José Antonio and María Elena. 
Email: maria.gonzalez@email.com."
```

### Running All Tests

```bash
# Run all Safe Harbor tests
python -m pytest tests/test_safe_harbor_*.py -v

# Run with detailed output
python -m pytest tests/test_safe_harbor_*.py -v -s

# Run specific test case
python -m pytest tests/test_safe_harbor_functional.py::TestSafeHarborFunctional::test_edge_case_medical_eponyms -v
```

### Test Configuration

Tests use mock responses to validate the interface without requiring the full pipeline implementation. This allows for:

- **Fast execution** - No external dependencies
- **Reliable results** - Consistent mock responses
- **Edge case testing** - Controlled test scenarios
- **Interface validation** - Ensures proper data flow

### Integration with CI/CD

Add to your test suite:

```yaml
# .github/workflows/test.yml
- name: Run Safe Harbor Tests
  run: |
    cd backend
    python -m pytest tests/test_safe_harbor_*.py -v --cov=app.core.data_impl.safe_harbor
```
```
