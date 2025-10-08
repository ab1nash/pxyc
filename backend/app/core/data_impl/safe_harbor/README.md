# Safe Harbor Module - HIPAA Safe Harbor De-identification

## Overview

This module implements the HIPAA Safe Harbor method for de-identifying Protected Health Information (PHI) in clinical free-text. It ensures that data passed to AI services is fully compliant with HIPAA Privacy Rule requirements.

## Architecture

```
Safe Harbor Module (data_impl/safe_harbor/)
├── models/                    # Request/Response data models
├── config/                    # Configuration management
├── engines/                   # Core logical units
│   ├── transformation_strategy.py    # Redact, Generalize, Pseudonymize, PassThrough
│   └── pseudonymization_engine.py   # Consistent token generation
└── pipeline/                  # Multi-stage detection
    ├── stage1_normalizer.py          # Text normalization
    ├── stage2_regex_matcher.py       # Pattern matching (regex)
    ├── stage3_gazetteer_lookup.py    # Dictionary lookup
    ├── stage4_heuristic_engine.py    # Contextual rules
    └── pipeline_orchestrator.py      # Coordinates all stages
```

## The 18 HIPAA Identifiers

Complete coverage of all identifiers specified in HIPAA Safe Harbor:

1. **Names** - Patient, relatives (pseudonymize)
2. **Geographic** - Cities, ZIP codes (pseudonymize/generalize)
3. **Dates & Ages** - Keep year only, ages >89 (generalize)
4. **Phone** - All formats (redact)
5. **Fax** - All formats (redact)
6. **Email** - Standard formats (redact)
7. **SSN** - With/without dashes (redact)
8. **MRN** - Medical record numbers (pseudonymize)
9. **Health Plan IDs** - Insurance IDs (pseudonymize)
10. **Account Numbers** - Financial accounts (redact)
11. **License Numbers** - Driver's licenses, etc. (redact)
12. **Vehicle IDs** - VINs, plates (redact)
13. **Device IDs** - Serial numbers (redact)
14. **URLs** - Web addresses (redact)
15. **IP Addresses** - IPv4/IPv6 (redact)
16. **Biometric References** - Keyword detection (redact)
17. **Photo References** - Keyword detection (redact)
18. **Other Unique IDs** - Catch-all (redact/pseudonymize)

## Multi-Stage Pipeline

### Stage 1: Text Normalization
- Unicode normalization (NFC)
- Whitespace standardization
- Preserves original for context-aware rules

### Stage 2: Regex Pattern Matching
- Pre-compiled patterns for structured PHI
- High-speed detection (target: <100ms)
- Covers identifiers 3-15

### Stage 3: Gazetteer Lookup
- Dictionary-based entity recognition
- Global dictionaries (names, cities, states)
- Tenant-specific lists (patient names, providers)
- **Medical eponym exclusion list** ⚠️ **CRITICAL - PREVENTS FALSE POSITIVES**
  - Terms like "Parkinson", "Alzheimer", "Hodgkin" are medical terms, NOT patient names
  - These are **PRESERVED** (not redacted) for clinical accuracy
  - Without this: "Parkinson's disease" would become "[NAME]'s disease" ❌
- Covers identifiers 1, 2

### Stage 4: Heuristic Engine
- Context-aware narrative PHI detection
- Age patterns: "45-year-old", "in his fifties"
- Relative dates: "3 weeks ago", "last Tuesday"
- Address patterns: "lives at 123 Main St"

### Stage 5: Transformation
- Four strategies: REDACT, GENERALIZE, PSEUDONYMIZE, PASS_THROUGH
- Consistent pseudonyms within document
- Optional cross-document consistency via HMAC

## Transformation Strategies

### REDACT (Simple Suppression)
```
"555-123-4567" → "[PHONE_REDACTED]"
```
**Use:** Phone, fax, email, SSN, IDs with no analytical value

### GENERALIZE (Reduce Precision)
```
"June 15, 2024" → "[2024]"
"92 years old" → "[AGE_90+]"
```
**Use:** Dates (keep year), ages >89

### PSEUDONYMIZE (Consistent Tokenization)
```
"Jane Doe" → "[PATIENT_NAME_1]" (all instances)
"Boston" → "[CITY_1]"
```
**Use:** Patient names, locations, MRNs - preserves narrative flow

### PASS_THROUGH (Whitelisted)
```
"Dr. Smith" → "Dr. Smith"
```
**Use:** Provider names (when whitelist enabled)

## Usage

### Basic Usage

```python
from app.core.data_core.safe_harbor_gateway import SafeHarborGateway

gateway = SafeHarborGateway()

response = gateway.deidentify_clinical_note(
    document_id="session_123",
    tenant_id="clinic_abc",
    assessment="Patient Jane Doe, 45yo, reports...",
    diagnosis="Major depressive disorder",
    treatment_plan="Continue therapy weekly"
)

if response.status == "SUCCESS":
    safe_assessment = response.sanitized_text_fields["assessment"]
    # Use safe_assessment for AI processing
```

### Via Existing DataAnonymizer

```python
from app.core.ai_core.data_anonymizer import DataAnonymizer

anonymizer = DataAnonymizer(use_safe_harbor=True)

safe_data = anonymizer.anonymize_session_data(
    session_data=session,
    user_id="user_123",
    clinic_id="clinic_abc"
)
```

## Configuration

Edit `config/safe_harbor_config.py` or pass config dict:

```python
config = {
    "enable_heuristics": True,
    "redact_provider_names": True,  # False to preserve provider names
    "enable_cross_document_consistency": False,
    "default_transformation": "PSEUDONYMIZE",
    "transformation_overrides": {
        "PHONE": "REDACT",
        "DATE": "GENERALIZE"
    }
}
```

## Data Resources

### Gazetteers (Dictionaries)
Location: `/backend/data/gazetteers/`
- Global: Common names, cities, states, medical eponyms
- Tenant-specific: Patient names, provider whitelists

### Regex Patterns
Location: `/backend/data/phi_patterns/`
- Pattern libraries for all structured identifiers
- Pre-compiled at startup for performance

## Logging

All operations logged to GCP via existing `logging_core`:
- `SDH_DATA_ANONYMIZED` - De-identification completed
- `SDH_DATA_ACCESSED` - Safe data retrieved
- **Never logs actual PHI** - only metadata (counts, types, rule IDs)

## Performance

- **Target SLO:** <100ms 99th percentile for typical clinical note
- **Optimization:** Pre-compiled regex, hash sets for gazetteers
- **Monitoring:** Processing time tracked per stage

## Limitations & Mitigation

### Identifier #18 (Catch-all)
**Limitation:** Rule-based systems cannot detect "unknown unknowns"

**Mitigation:**
1. Maintain tenant-specific unique ID dictionaries
2. Implement manual review protocol (0.1% sampling)
3. Continuous improvement feedback loop

### Provider Name Distinction
**Limitation:** Hard to distinguish patient vs provider names in free text

**Solution:**
- Default: Redact ALL names (safest)
- Optional: Use provider whitelist (configurable risk)

## Fail-Closed Philosophy

On any error:
- ❌ NEVER return raw or partially processed data
- ✅ Return FAILURE status explicitly
- ✅ Log error without exposing PHI
- ✅ Downstream AI receives empty data (safe)

## Testing

### Unit Tests
- Each regex pattern tested individually
- Each heuristic rule tested in isolation
- All transformation strategies tested

### Integration Tests
- End-to-end pipeline with mock clinical notes
- Edge cases: empty docs, no PHI, overlapping PHI

### Quantitative Validation
- Gold standard dataset with human annotations
- Metrics: **Recall >99.5%** (critical), Precision >95%
- Per-category breakdown for all 18 identifiers

## Compliance Documentation

Artifacts for HIPAA audit:
1. This technical documentation
2. Version-controlled rule/gazetteer repository
3. Quantitative validation reports (precision/recall)
4. Manual review logs
5. Configuration files

## Future Enhancements

- [ ] Cross-document consistency with secrets manager integration
- [ ] Dynamic resource reloading endpoint
- [ ] Manual review interface
- [ ] Synthetic test data generator
- [ ] Enhanced regex patterns from production analysis
- [ ] Expanded gazetteer coverage

## References

- HIPAA Privacy Rule: 45 CFR § 164.514(b)(2)
- HHS Safe Harbor Method: https://www.hhs.gov/hipaa/for-professionals/privacy/special-topics/de-identification/
