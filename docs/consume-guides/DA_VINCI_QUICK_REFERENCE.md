# Da Vinci Workflows - Quick Reference Guide

**For**: Frontend Integration & Testing  
**Date**: October 25, 2025

---

## 🎯 Complete Workflow Integration

### Step-by-Step: From Appointment to PA Approval

```
┌─────────────────────────────────────────────────────────────┐
│ 1. APPOINTMENT BOOKING (Existing: scheduler.py)             │
│    └─→ User selects service type: "Psychotherapy, 45 min"   │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. CHECK COVERAGE REQUIREMENTS (CRD) ✅ NEW                 │
│    POST /api/v1/crd/check                                   │
│    {                                                        │
│      "patient_id": "p1",                                    │
│      "payer_id": "test_payer",                              │
│      "provider_id": "provider-1",                           │
│      "service_code": "90834"                                │
│    }                                                        │
│    Response: {"pa_required": true, "reason": "..."}         │
└─────────────────────────────────────────────────────────────┘
                            ↓ (if PA required)
┌─────────────────────────────────────────────────────────────┐
│ 3. FETCH & PREPOPULATE QUESTIONNAIRE (DTR) ✅ NEW          │
│    POST /api/v1/dtr/prepopulate                             │
│    {                                                        │
│      "payer_id": "test_payer",                              │
│      "service_code": "90834",                               │
│      "patient_id": "p1",                                    │
│      "session_id": "s1"                                     │
│    }                                                        │
│    Response: QuestionnaireResponse with pre-filled data     │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 4. PROVIDER REVIEWS & EDITS (Frontend Form)                │
│    └─→ Display questionnaire, allow edits, validate        │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 5. SUBMIT PRIOR AUTHORIZATION (PAS) ✅ Existing            │
│    POST /api/v1/prior-authorization/submit                  │
│    {                                                        │
│      "patient_id": "p1",                                    │
│      "appointment_id": "a1",                                │
│      "payer_id": "test_payer",                              │
│      "service_codes": ["90834"],                            │
│      "diagnosis_codes": ["F41.1"],                          │
│      "questionnaire_response": {...}                        │
│    }                                                        │
│    Response: {"status": "approved", "auth_number": "..."}   │
└─────────────────────────────────────────────────────────────┘
```

---

## 📋 API Endpoints Quick Reference

### 1. Coverage Requirements Discovery (CRD)

**Check if PA is required:**
```http
POST /api/v1/crd/check
Content-Type: application/json

{
  "patient_id": "patient-123",
  "payer_id": "test_payer",
  "provider_id": "provider-1",
  "service_code": "90834",
  "appointment_date": "2024-12-01T10:00:00Z"
}

Response 200 OK:
{
  "pa_required": true,
  "reason": "Service 90834 requires prior authorization for this payer",
  "card_details": {
    "summary": "Prior Authorization Required",
    "indicator": "warning"
  }
}
```

### 2. Documentation Templates & Rules (DTR)

**Fetch questionnaire only:**
```http
POST /api/v1/dtr/questionnaire
Content-Type: application/json

{
  "payer_id": "test_payer",
  "service_code": "90834"
}

Response 200 OK:
{
  "questionnaire": {
    "resourceType": "Questionnaire",
    "id": "q-90834",
    "item": [...]
  },
  "error": null
}
```

**Fetch and prepopulate questionnaire:**
```http
POST /api/v1/dtr/prepopulate
Content-Type: application/json

{
  "payer_id": "test_payer",
  "service_code": "90834",
  "patient_id": "patient-123",
  "session_id": "session-456"
}

Response 200 OK:
{
  "questionnaire_response": {
    "resourceType": "QuestionnaireResponse",
    "status": "in-progress",
    "subject": {"reference": "Patient/patient-123"},
    "item": [
      {
        "linkId": "patient_first_name",
        "text": "Patient first name",
        "answer": [{"valueString": "John"}]
      },
      {
        "linkId": "diagnosis",
        "text": "Primary diagnosis",
        "answer": [{"valueString": "['F41.1']"}]
      }
    ]
  },
  "error": null
}
```

### 3. Prior Authorization Support (PAS)

**Submit PA request:**
```http
POST /api/v1/prior-authorization/submit
Content-Type: application/json

{
  "patient_id": "patient-123",
  "appointment_id": "appt-456",
  "payer_id": "test_payer",
  "service_codes": ["90834"],
  "diagnosis_codes": ["F41.1"],
  "questionnaire_response": {
    "resourceType": "QuestionnaireResponse",
    "item": [...]
  }
}

Response 200 OK:
{
  "id": "pa-789",
  "appointment_id": "appt-456",
  "payer_id": "test_payer",
  "status": "approved",
  "authorization_number": "AUTH-2025-12345",
  "end_date": "2026-10-25"
}
```

**Check PA status:**
```http
GET /api/v1/prior-authorization/status?payer_id=test_payer&claim_id=pa-789

Response 200 OK:
{
  "id": "pa-789",
  "status": "approved",
  "authorization_number": "AUTH-2025-12345",
  "end_date": "2026-10-25"
}
```

---

## 🧪 Testing Against Da Vinci Test-EHR

### Prerequisites
```bash
# 1. Initialize database (includes payers, visit types, organizations, providers)
cd backend
python init_db.py --clinic default_clinic

# 2. Start Da Vinci test-ehr (in separate terminal)
# See: docs/davinci-pas/QUICK_START_CHECKLIST.md
cd ~/davinci/test-ehr
mvn spring-boot:run -Dspring-boot.run.arguments=--server.port=8080

# 3. Start Pxyc backend
cd backend
python main.py
```

### Test Commands

**1. Test CRD:**
```bash
curl -X POST http://localhost:8001/api/v1/crd/check \
  -H 'Content-Type: application/json' \
  -d '{
    "patient_id": "p1",
    "payer_id": "davinci_local",
    "provider_id": "provider-1",
    "service_code": "90834"
  }'
```

**2. Test DTR:**
```bash
curl -X POST http://localhost:8001/api/v1/dtr/prepopulate \
  -H 'Content-Type: application/json' \
  -d '{
    "payer_id": "davinci_local",
    "service_code": "90834",
    "patient_id": "p1",
    "session_id": "s1"
  }'
```

**3. Test PAS:**
```bash
curl -X POST http://localhost:8001/api/v1/prior-authorization/submit \
  -H 'Content-Type: application/json' \
  -d '{
    "patient_id": "p1",
    "appointment_id": "a1",
    "payer_id": "davinci_local",
    "service_codes": ["90834"],
    "diagnosis_codes": ["F41.1"]
  }'
```

---

## 💾 Database Models Reference

### Payer Configuration
```python
# Already exists - just configure endpoints
Payer(
    id='payer_id',
    name='Insurance Name',
    payer_fhir_endpoint_crd='https://payer.com/cds-services',  # For CRD
    payer_fhir_endpoint_dtr='https://payer.com/fhir',          # For DTR
    payer_fhir_endpoint_pas='https://payer.com/fhir',          # For PAS
    payer_auth_server_endpoint='https://payer.com/oauth/token',
    supported_workflows=['CRD', 'DTR', 'PAS'],
    requires_pre_auth_codes=['90834', '90837']
)
```

### Visit Type (CPT Mapping)
```python
# New - maps service types to CPT codes
VisitType(
    id='psychotherapy_45',
    name='Psychotherapy, 45 minutes',
    cpt_code='90834',
    duration_minutes=45,
    requires_pre_auth=True
)
```

### Prior Authorization
```python
# Tracks PA workflow
PriorAuthorization(
    id='pa-123',
    patient_id='p1',
    appointment_id='a1',
    payer_id='test_payer',
    status='approved',  # pending, approved, denied, pended, error
    authorization_number='AUTH-2025-12345',
    end_date='2026-10-25',
    fhir_request_bundle={...},   # Full FHIR Bundle sent
    fhir_response_bundle={...}   # Full FHIR Bundle received
)
```

---

## 🎨 Frontend Integration Checklist

### Phase 1: Manual Triggers (Current)
- [ ] Add "Check PA Requirement" button to appointment form
- [ ] Display CRD results to user
- [ ] Add "Fetch Questionnaire" button when PA required
- [ ] Display DTR questionnaire form
- [ ] Allow provider to edit questionnaire answers
- [ ] Include questionnaire in PA submission
- [ ] Display PA status on dashboard

### Phase 2: Automation (Future)
- [ ] Auto-trigger CRD when service type selected
- [ ] Auto-fetch DTR questionnaire when PA required
- [ ] Pre-populate form in background
- [ ] Auto-refresh PA status

### Phase 3: Enhanced UX (Future)
- [ ] Real-time PA status updates via websockets
- [ ] In-app alerts for PA denials
- [ ] Historical PA tracking per patient
- [ ] Payer-specific form customization

---

## 🔧 Environment Configuration

### Backend Environment Variables
```bash
# Da Vinci Test-EHR (Local)
PAYER_DAVINCI_LOCAL_PAS_ENDPOINT=http://localhost:8080/test-ehr/r4
PAYER_DAVINCI_LOCAL_AUTH_URL=none
PAYER_DAVINCI_LOCAL_CLIENT_ID=none
PAYER_DAVINCI_LOCAL_CLIENT_SECRET=none

# HAPI Public Test Server
PAYER_HAPI_TEST_PAS_ENDPOINT=http://hapi.fhir.org/baseR4
PAYER_HAPI_TEST_AUTH_URL=none
PAYER_HAPI_TEST_CLIENT_ID=none
PAYER_HAPI_TEST_CLIENT_SECRET=none

# Real Payer (when contracts signed)
PAYER_BCBS_CA_CRD_ENDPOINT=https://bcbs.com/cds-services
PAYER_BCBS_CA_DTR_ENDPOINT=https://bcbs.com/fhir
PAYER_BCBS_CA_PAS_ENDPOINT=https://bcbs.com/fhir
PAYER_BCBS_CA_AUTH_URL=https://bcbs.com/oauth/token
PAYER_BCBS_CA_CLIENT_ID=your_client_id
PAYER_BCBS_CA_CLIENT_SECRET=your_client_secret
```

---

## ⚠️ Error Handling

### Common Scenarios

**1. CRD Service Unavailable**
```json
{
  "pa_required": true,
  "reason": "Service 90834 requires prior authorization (CRD unavailable)",
  "card_details": null
}
```
→ Falls back to static `requires_pre_auth_codes` in Payer model

**2. No DTR Questionnaire Found**
```json
{
  "questionnaire_response": null,
  "error": "No questionnaire found for service code"
}
```
→ Skip DTR, submit PA without questionnaire

**3. PA Submission Failure**
```json
{
  "id": "pa-123",
  "status": "error",
  "denial_reason": "Network error: Request timed out"
}
```
→ Retry or alert user to try again

---

## 📊 Status Values Reference

### PriorAuthorization.status
- `pending` - Submitted, waiting for response
- `approved` - PA approved by payer
- `denied` - PA denied by payer
- `pended` - Additional info required (use $inquire to check)
- `error` - Technical or network error

### ClaimResponse.outcome (from payer)
- `complete` - PA approved
- `queued` - PA pended, needs follow-up
- `error` - PA denied or business rule violation

---

## 🚀 Quick Start for Frontend Developers

### 1. Test Backend Locally
```bash
# In backend/
python init_db.py --clinic default_clinic
python main.py

# In browser
http://localhost:8001/docs  # Swagger UI with all endpoints
```

### 2. Test CRD Flow
```javascript
// Check if PA required
const response = await fetch('http://localhost:8001/api/v1/crd/check', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    patient_id: 'p1',
    payer_id: 'test_payer',
    provider_id: 'provider-1',
    service_code: '90834'
  })
});
const { pa_required, reason } = await response.json();
if (pa_required) {
  alert(`PA Required: ${reason}`);
}
```

### 3. Test DTR Flow
```javascript
// Fetch and prepopulate questionnaire
const response = await fetch('http://localhost:8001/api/v1/dtr/prepopulate', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    payer_id: 'test_payer',
    service_code: '90834',
    patient_id: 'p1',
    session_id: 's1'
  })
});
const { questionnaire_response } = await response.json();
// Display questionnaire_response.item[] in form
```

### 4. Submit PA with DTR Data
```javascript
const response = await fetch('http://localhost:8001/api/v1/prior-authorization/submit', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    patient_id: 'p1',
    appointment_id: 'a1',
    payer_id: 'test_payer',
    service_codes: ['90834'],
    diagnosis_codes: ['F41.1'],
    questionnaire_response: questionnaire_response  // From DTR step
  })
});
const pa = await response.json();
if (pa.status === 'approved') {
  alert(`PA Approved! Auth#: ${pa.authorization_number}`);
}
```

---

## 📚 Additional Resources

- **Implementation Details**: `backend/PHASE3_COMPLETE_SUMMARY.md`
- **CRD/DTR Specific**: `backend/PHASE3_EPIC_3.2_3.3_COMPLETE.md`
- **Da Vinci Setup**: `docs/davinci-pas/QUICK_START_CHECKLIST.md`
- **Test Results**: `backend/PHASE3_TEST_RESULTS.md`
- **API Docs**: http://localhost:8001/docs (when backend running)

---

**Questions?** All three workflows are implemented and tested. Ready for frontend integration!

