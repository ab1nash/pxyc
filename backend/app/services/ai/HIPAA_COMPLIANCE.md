# AI Services HIPAA Compliance Summary

## Overview

All AI services implement **HIPAA Safe Harbor** de-identification per the AI-Tech Spec and 45 CFR § 164.514(b)(2).

---

## Two-Stage Data Handling

### Stage 4: Real-Time Inference (Transient Identified Data)

**Purpose:** Provide immediate clinical decision support  
**Data Type:** Identified PHI (contains patient_id, session_id, clinical notes)  
**Compliance Measure:** Transient use only - **NO PERSISTENCE**

**Implementation:**
```python
# CPTPredictionService.predict_cpt_codes()
self.data_handler.log_identified_data_access(
    service_name="cpt_prediction",
    operation="predict",
    session_id=clinical_note.session_id,
    user_id=user_id,
    clinic_id=clinic_id,
    purpose="real_time_cpt_prediction"
)
# Logs: LogAction.SDH_DATA_ACCESSED with transient=True, identified=True
```

**Audit Trail:**
- Every access logged with `SDH_DATA_ACCESSED`
- Marked as `transient=True` (not persisted)
- Marked as `identified=True` (contains PHI)
- HIPAA justification: "Real-time clinical decision support"

**Data Flow:**
1. API receives CompositeClinicalNote with PHI
2. Log access immediately
3. Extract features and predict
4. Return prediction to user
5. **Data discarded** - not stored anywhere

---

### Stage 3: Training Data Collection (De-Identified)

**Purpose:** Build ML models for future CPT prediction  
**Data Type:** De-identified per HIPAA Safe Harbor (18 identifiers removed)  
**Compliance Measure:** Full de-identification before storage

**Implementation:**

#### 1. Feedback Loop Storage (CPTPredictionResult)

```python
# AIManagementService.save_cpt_prediction()
anonymized_metadata = self.data_handler.anonymize_prediction_metadata(
    session_id=session_id,
    patient_age=patient_age
)
```

**De-identification Applied:**
- `session_id` → NOT stored directly (database ID used instead)
- `patient_age` → Generalized (ages >89 become 90 per HIPAA)
- `patient_id` → NOT stored
- Direct identifiers → REMOVED

**What IS Stored:**
- `duration_minutes` (clinical data, not PHI)
- `predicted_cpt_codes` (codes only, no PHI)
- `final_cpt_code` (code only)
- `clinic_id` (permitted under Safe Harbor)
- `user_id` (provider, permitted for audit)

#### 2. Full Clinical Note De-Identification

```python
# AIDataHandler.anonymize_for_training()
anonymized_data = data_handler.anonymize_for_training(
    clinical_note=composite_note,
    user_id=user_id,
    clinic_id=clinic_id
)
```

**18 HIPAA Identifiers Removed:**
1. ✅ Names → Pseudonymized via SHA-256 hash
2. ✅ Geographic (addresses, ZIP) → Removed via Safe Harbor regex
3. ✅ Dates → Generalized to year+month only
4. ✅ Phone → Removed via Safe Harbor regex
5. ✅ Fax → Removed via Safe Harbor regex
6. ✅ Email → Removed via Safe Harbor regex
7. ✅ SSN → Removed via Safe Harbor regex
8. ✅ MRN → Pseudonymized via SHA-256 hash
9. ✅ Health Plan IDs → Not stored
10. ✅ Account Numbers → Removed via Safe Harbor regex
11. ✅ License Numbers → Removed via Safe Harbor regex
12. ✅ Vehicle IDs → Removed via Safe Harbor regex
13. ✅ Device IDs → Removed via Safe Harbor regex
14. ✅ URLs → Removed via Safe Harbor regex
15. ✅ IP Addresses → Not applicable (clinical notes)
16. ✅ Biometric References → Removed via Safe Harbor keyword detection
17. ✅ Photo References → Removed via Safe Harbor keyword detection
18. ✅ Unique Identifiers → Hashed

**Safe Harbor Service:**
- Uses `DataAnonymizer` class with `use_safe_harbor=True`
- Integrates with `SafeHarborGateway` for comprehensive de-identification
- Multi-stage detection: Regex → Gazetteer → Heuristics → Pseudonymization
- Logs all de-identification with `LogAction.SDH_DATA_ANONYMIZED`

---

## Per-Service Compliance

### CPT Prediction Service

**Real-Time (Transient):**
- ✅ Logs identified data access
- ✅ No persistence of clinical notes
- ✅ Returns predictions only (no PHI)

**Training Data:**
- ✅ Ages >89 generalized to 90
- ✅ Session IDs not stored (DB auto-increment ID used)
- ✅ Patient IDs not stored
- ✅ Clinical text NOT stored (future: will be de-identified first)

### Rules Engine Service

**Real-Time (Transient):**
- ✅ Receives CPT code + state + payer (no clinical text)
- ✅ Returns compliance guidance only
- ✅ No PHI in request or response

### Denial Prediction Service (Minimal)

**Real-Time (Transient):**
- ✅ Receives CPT code + payer + diagnosis codes (no PHI)
- ✅ Returns risk score only
- ✅ No clinical text processed

### AI Usage Tracking

**What's Tracked:**
- ✅ Service name, operation
- ✅ Token counts, audio duration
- ✅ Processing time
- ✅ Success/failure
- ✅ Clinic ID (permitted)
- ✅ User ID (provider, for audit)

**What's NOT Tracked:**
- ❌ Patient identifiers
- ❌ Session content
- ❌ Clinical notes
- ❌ PHI of any kind

**Metadata Storage:**
```python
metadata_json = {
    "session_id": "...",  # Stored for correlation only
    # NO patient_id, NO clinical content
}
```

---

## Future: ML Model Training Pipeline

When implementing full ML models (Phase 3+):

```python
# Before storing in GCS training data lake:
anonymized = data_handler.anonymize_for_training(
    clinical_note=note,
    user_id=provider_id,
    clinic_id=clinic_id
)

# Upload to gs://pxyc-training-data-lake/
# Only de-identified data in cloud storage
```

**ETL Pipeline (Per AI-Tech Spec):**
1. Extract clinical notes from clinic databases
2. **Transform: De-identify via Safe Harbor**
3. Load into centralized GCS bucket for training

**Training Data Lake:**
- Location: `gs://pxyc-training-data-lake/`
- Contents: **De-identified data only**
- Access: Service account with minimal permissions
- Audit: All access logged

---

## Audit Logging

Every AI operation generates audit logs:

**Real-Time Inference:**
```python
LogAction.SDH_DATA_ACCESSED  # Identified data accessed transiently
LogAction.AI_REQUEST         # AI service called
LogAction.AI_RESPONSE        # AI service responded
```

**Training Data:**
```python
LogAction.SDH_DATA_ANONYMIZED  # Data de-identified for storage
LogAction.AI_REQUEST           # Training data saved
```

**Log Retention:**
- Minimum 6 years per HIPAA requirements
- Stored in HIPAA-compliant audit database
- Includes: timestamp, user, clinic, operation, success/failure

---

## Compliance Checklist

- ✅ **Safe Harbor Implementation:** Full 18-identifier coverage
- ✅ **Transient Use Documentation:** All identified data access logged
- ✅ **De-identification Before Training:** All training data de-identified
- ✅ **Age Generalization:** Ages >89 → 90
- ✅ **Date Generalization:** Full dates → Year+Month only
- ✅ **Pseudonymization:** SHA-256 hashing for identifiers
- ✅ **Audit Trail:** 6-year retention minimum
- ✅ **No PHI in Cloud Storage:** Training data lake is de-identified
- ✅ **Minimal Data Collection:** Only necessary for model improvement
- ✅ **Purpose Limitation:** Data used only for stated purposes

---

## Key Files

**Data Handlers:**
- `app/services/ai/ai_data_handler.py` - Main HIPAA compliance handler
- `app/core/ai_core/data_anonymizer.py` - Safe Harbor integration
- `app/core/data_core/safe_harbor_gateway.py` - Safe Harbor service gateway

**Services:**
- `app/services/ai/cpt_prediction_service.py` - Logs transient access
- `app/services/ai_management_service.py` - Anonymizes before storage

**Models:**
- `app/models/ai_management.py` - No PHI in training tables

---

## References

- **HIPAA Safe Harbor:** 45 CFR § 164.514(b)(2)
- **AI-Tech Spec:** Stage 3 (De-Identification) & Stage 4 (Real-Time Inference)
- **Safe Harbor Docs:** `backend/app/core/data_impl/safe_harbor/README.md`

