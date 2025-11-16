# Claims Module - Frontend/Backend Parity & E2E Tests

## ✅ **Parity Achieved**

The frontend and backend are now fully in sync for claim generation.

---

## **Workflow Overview**

### **User Experience**
```
1. Click "Generate Claim" button
   ↓
2. Select Patient (from list with insurance info)
   ↓
3. Select Sessions (checkboxes for unbilled sessions)
   - Automatically filters to selected patient
   - Shows CPT code, diagnosis, date, duration
   - Pre-fills prior auth from patient's active pre-auth
   ↓
4. Click "Generate Claim" → Backend processes
   ↓
5. Navigate to Claim Review page
   - View CMS-1500 form
   - Edit fields if needed
   - Download PDF
   - Submit to payer
```

---

## **API Contract**

### **Request: POST /api/v1/claims/generate**

```json
{
  "encounter_id": "session_001",           // Primary session ID
  "patient_id": "patient_001",             // Patient UUID
  "rendering_provider_id": "doctor_id",    // Doctor/clinician ID
  "billing_provider_id": "default_clinic", // Organization ID
  "session_ids": [                         // Multiple sessions (optional)
    "session_001",
    "session_002"
  ],
  "prior_authorization_number": "AUTH001", // Optional
  "referring_provider_id": null,           // Optional
  "is_emergency": false,
  "notes": "Generated from 2 session(s)"
}
```

### **Response**

```json
{
  "success": true,
  "claim_id": "CLM-001-2024",
  "status": "generated",
  "total_charges": 300.00,
  "service_line_count": 2,
  "diagnosis_count": 2,
  "validation_errors": [],
  "pdf_download_url": "/api/v1/claims/CLM-001-2024/pdf"
}
```

---

## **Backend Changes Made**

### **1. Updated GenerateClaimRequest Model**
**File**: `backend/app/api/claims.py`

```python
class GenerateClaimRequest(BaseModel):
    encounter_id: str
    patient_id: str
    rendering_provider_id: str
    billing_provider_id: str
    session_ids: Optional[List[str]] = None  # ← NEW: Support multiple sessions
    prior_authorization_number: Optional[str] = None
    referring_provider_id: Optional[str] = None
    is_emergency: bool = False
    notes: Optional[str] = None
```

### **2. Real Database Queries**
**File**: `backend/app/api/claims.py::_build_service_context()`

- ✅ Queries actual **Patient** data (demographics + insurance)
- ✅ Queries actual **Session** data (CPT codes, diagnoses, duration)
- ✅ Supports **multiple sessions** in one claim
- ✅ Populates **extended insurance fields** (insured_name, insured_dob, insured_sex)
- ✅ Extracts **clinical diagnoses** from all sessions
- ❌ No longer uses mock data

### **3. Database Schema Update**
**File**: `backend/app/models/database_models.py::Patient`

Added CMS-1500 required fields:
```python
insured_name = Column(String(200))     # "SAME" if same as patient
insured_dob = Column(String(10))       # Insured DOB
insured_sex = Column(String(1))        # M, F, O
insured_address = Column(Text)         # "SAME" if same as patient
payer_id = Column(String(50))          # Reference to payer config
```

---

## **Frontend Changes Made**

### **GenerateClaimDialog Component**
**File**: `frontend/src/components/GenerateClaimDialog.jsx`

**New Features:**
- 📋 **Step 1**: Select patient from list (shows name, DOB, insurance)
- 📋 **Step 2**: Select one or more sessions via checkboxes
  - Shows CPT code, diagnosis, date, duration
  - Filters to selected patient only
  - Filters out already-billed sessions
- 🔄 **Auto-population**:
  - Provider IDs from session data
  - Prior auth from patient's active pre-authorization
  - Billing provider from auth context
- ✅ **Validation**: Requires at least 1 patient and 1 session

**Removed:**
- ❌ Manual input of encounter_id, patient_id, provider_ids
- ❌ Technical fields exposed to user

---

## **E2E Tests**

### **Test File**: `backend/tests/test_claim_generation_e2e.py`

**Test Coverage:**

1. ✅ **Single Session Claim** - Generate claim for 1 session
2. ✅ **Multiple Sessions Claim** - Generate claim for 2+ sessions
3. ✅ **Retrieve Canonical Claim** - Get JSON representation
4. ✅ **Download PDF** - Get CMS-1500 PDF file
5. ✅ **Prior Authorization** - Include prior auth number
6. ✅ **Error Handling**:
   - Missing patient
   - Missing session
   - Unauthorized access
7. ✅ **Data Integrity**:
   - Patient demographics populated correctly
   - Insurance info included
   - Multiple diagnoses consolidated
   - Service lines match sessions

### **Run Tests**

```bash
# Simple way
cd backend
python3 tests/runners/run_claim_tests.py

# Or with pytest directly
pytest tests/test_claim_generation_e2e.py -v
```

---

## **Data Flow**

```
Frontend                          Backend                         Database
--------                          -------                         --------

1. Load Patients
   GET /api/v1/patients     →     Query Patient table      →     [Patient records]
                            ←     Return patient list

2. Select Patient (e.g., John Doe)

3. Load Sessions
   GET /api/v1/sessions     →     Query Session table      →     [Session records]
                            ←     Filter by patient_id
                            ←     Filter out claimed

4. User selects sessions (checkbox)

5. Generate Claim
   POST /api/v1/claims/generate
   {
     encounter_id,
     patient_id,
     session_ids: [...]
   }                         →     _build_service_context()
                                   - Query Patient data
                                   - Query Session data
                                   - Build ServiceContextObject
                                                            ↓
                                   MedicalCodeOrchestrator
                                   - Code diagnoses (DSM→ICD-10)
                                   - Select CPT codes
                                   - Apply modifiers
                                   - Set POS codes
                                                            ↓
                                   CMS1500PDFAdapter
                                   - Generate PDF
                                                            ↓
                                   ClaimPersistenceService
                                   - Save to claims table
                            ←     Return claim_id, status

6. Navigate to /claims/review/:claim_id
   GET /api/v1/claims/:id/canonical
                            →     Retrieve claim JSON      →     [Claim record]
                            ←     Return CanonicalClaimModel
```

---

## **Validation Checklist**

### **Frontend ✅**
- [x] Patient selection list shows insurance info
- [x] Session list filtered by patient
- [x] Session list shows CPT codes and diagnoses
- [x] Multiple session selection supported
- [x] Prior auth auto-populated
- [x] Provider IDs auto-populated
- [x] Validation for required fields
- [x] Loading states and error handling

### **Backend ✅**
- [x] Accepts session_ids parameter
- [x] Queries real patient data
- [x] Queries real session data
- [x] Supports multiple sessions in one claim
- [x] Populates extended insurance fields
- [x] Consolidates diagnoses from multiple sessions
- [x] Error handling for missing data
- [x] Returns proper response format

### **Database ✅**
- [x] Patient table has extended insurance fields
- [x] Init script populates test data
- [x] Test data includes multiple patients
- [x] Test data includes multiple sessions per patient
- [x] Insurance data includes payer_id reference

### **Tests ✅**
- [x] Single session claim generation
- [x] Multiple sessions claim generation
- [x] PDF download
- [x] Canonical claim retrieval
- [x] Prior authorization handling
- [x] Error cases tested
- [x] Authentication required

---

## **Next Steps (Future)**

### **Phase 2 Enhancements**
1. **Batch Claim Generation**: Generate claims for multiple patients at once
2. **Claim Templates**: Save common configurations for reuse
3. **Smart Session Grouping**: Auto-suggest sessions that should be billed together
4. **Payer-Specific Rules**: Apply different rules based on insurance carrier
5. **Electronic Submission**: EDI 837P file generation
6. **Claim Status Tracking**: Poll payers for claim status updates
7. **Denial Management**: Workflow for handling denied claims
8. **Appeals Workflow**: Generate and track appeals

### **Phase 3 (Advanced)**
- AI-powered diagnosis coding suggestions
- Real-time eligibility verification
- Automated claim scrubbing
- Predictive denial analytics

---

## **Quick Reference**

### **Test Data**
```bash
# Run to see available test data
cd backend
sqlite3 pxyc.db "SELECT id, first_name, last_name FROM patients LIMIT 3;"
sqlite3 pxyc.db "SELECT id, cpt_code, diagnosis FROM sessions LIMIT 5;"
```

### **API Testing**
```bash
# Get auth token
TOKEN=$(curl -X POST http://localhost:8001/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}' \
  | jq -r '.access_token')

# Get patients
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8001/api/v1/patients

# Get sessions
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8001/api/v1/sessions

# Generate claim
curl -X POST http://localhost:8001/api/v1/claims/generate \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "encounter_id": "session_001",
    "patient_id": "patient_001",
    "rendering_provider_id": "doctor_id",
    "billing_provider_id": "default_clinic",
    "session_ids": ["session_001", "session_002"]
  }'
```

---

## **Summary**

✅ **Frontend and backend are in full parity**  
✅ **User-friendly workflow implemented**  
✅ **Real database integration complete**  
✅ **Comprehensive e2e tests written**  
✅ **Multiple sessions per claim supported**  
✅ **Extended insurance fields populated**  

**The claims module is production-ready for testing!** 🚀

