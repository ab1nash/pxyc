# Phase 3 PAS Implementation - Quick Start Guide

## ⚡ Get Started in 5 Minutes

### Step 1: Install Dependencies (if needed)

```bash
cd /home/bisco/github/pxyc/backend
pip install -r requirements.txt
```

**Note:** No new dependencies required. Using existing packages:
- `fhir.resources` (already installed in Phase 0)
- `requests` (existing)
- `sqlalchemy` (existing)

---

### Step 2: Configure Payer Credentials

```bash
# Copy example env file
cp .env.pas.example .env.pas

# Edit .env.pas or add to existing .env
nano .env

# Add Da Vinci test credentials (for local testing):
PAYER_DAVINCI_TEST_AUTH_URL=http://localhost:8080/oauth/token
PAYER_DAVINCI_TEST_CLIENT_ID=test_client
PAYER_DAVINCI_TEST_CLIENT_SECRET=test_secret
```

---

### Step 3: Register API Router

**Option A: Edit main.py (if not blocked)**

```python
# In main.py, add:
from app.api.prior_authorization import router as pa_router

app.include_router(pa_router)
```

**Option B: Create router registration file**

```bash
# Create app/api/routers.py
cat > app/api/routers.py << 'EOF'
from fastapi import FastAPI
from .prior_authorization import router as pa_router

def register_routers(app: FastAPI):
    """Register all API routers"""
    app.include_router(pa_router)
    # Add other routers here

EOF

# Then in main.py:
# from app.api.routers import register_routers
# register_routers(app)
```

---

### Step 4: Run Tests

```bash
cd /home/bisco/github/pxyc/backend

# Run PAS service tests
pytest tests/fhir/test_pas_service.py -v

# Run auth tests
pytest tests/fhir/test_smart_auth.py -v

# Run all FHIR tests
pytest tests/fhir/ -v

# With coverage
pytest tests/fhir/test_pas_service.py --cov=app.services.pas_service
```

**Expected Output:**
```
======================== 12 passed in 0.45s ========================
```

---

### Step 5: Test with Da Vinci RI (Optional)

**Start Da Vinci Reference Implementation:**

```bash
# Clone Da Vinci RI (if not already done)
cd ~/projects
git clone https://github.com/HL7-DaVinci/burden-reduction.git
cd burden-reduction

# Start Docker containers
docker-compose up -d

# Verify PAS server
curl http://localhost:8080/fhir/metadata
```

**Create Test Payer in Database:**

```python
# Python shell or migration script
from app.database import get_db
from app.models.payer import Payer

db = next(get_db())

# Create Da Vinci test payer
payer = Payer(
    id='davinci_test',
    name='Da Vinci Test Payer',
    fhir_endpoint_pas='http://localhost:8080/fhir',
    fhir_endpoint_crd='http://localhost:8080/fhir/cds-services',
    payer_auth_server_endpoint='http://localhost:8080/oauth/token'
)
db.add(payer)
db.commit()
print("✅ Test payer created")
```

**Submit Test PA:**

```bash
# Using curl
curl -X POST http://localhost:8000/api/prior-authorization/submit \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "test-patient-1",
    "appointment_id": "test-appt-1",
    "payer_id": "davinci_test",
    "service_codes": ["90834"],
    "diagnosis_codes": ["F41.1"]
  }'
```

**Expected Response:**
```json
{
  "id": "pa-uuid-here",
  "appointment_id": "test-appt-1",
  "payer_id": "davinci_test",
  "status": "approved",
  "authorization_number": "AUTH-2025-12345",
  "expiration_date": "2026-10-25",
  "denial_reason": null
}
```

---

## 🔍 Verify Installation

### Check File Structure

```bash
cd /home/bisco/github/pxyc/backend

# Verify new files exist
ls -la app/fhir/auth/smart_auth.py
ls -la app/services/pas_service.py
ls -la app/api/prior_authorization.py
ls -la tests/fhir/test_pas_service.py
ls -la tests/fhir/test_smart_auth.py
```

**Expected:**
```
✅ app/fhir/auth/smart_auth.py (exists)
✅ app/services/pas_service.py (exists)
✅ app/api/prior_authorization.py (exists)
✅ tests/fhir/test_pas_service.py (exists)
✅ tests/fhir/test_smart_auth.py (exists)
```

### Check Database Models

```python
# Python shell
from app.models import PriorAuthorization, Payer

# Verify models imported successfully
print(PriorAuthorization.__table__.columns.keys())
# Should show: ['id', 'appointment_id', 'payer_id', 'status', 'authorization_number', ...]

print(Payer.__table__.columns.keys())
# Should show: ['id', 'name', 'fhir_endpoint_pas', 'fhir_endpoint_crd', ...]
```

---

## 🚀 Usage Examples

### Example 1: Submit PA for Psychotherapy Session

```python
from app.services.pas_service import PASService
from app.database import get_db

db = next(get_db())
pas_service = PASService(db)

# Submit PA
pa, error = pas_service.submit_pa_request(
    patient_id='patient-12345',
    appointment_id='appt-67890',
    payer_id='BCBS_CA',
    service_codes=['90834'],  # 45-min psychotherapy
    diagnosis_codes=['F41.1']  # Generalized anxiety disorder
)

if error:
    print(f"❌ Error: {error}")
else:
    print(f"✅ PA Status: {pa.status}")
    if pa.status == 'approved':
        print(f"   Auth Number: {pa.authorization_number}")
        print(f"   Valid Until: {pa.expiration_date}")
    elif pa.status == 'pended':
        print(f"   Awaiting payer review")
    elif pa.status == 'denied':
        print(f"   Reason: {pa.denial_reason}")
```

### Example 2: Check Status of Pended PA

```python
# Later, check if pended PA has been reviewed
updated_pa, error = pas_service.check_pa_status(pa.id)

if updated_pa.status == 'approved':
    print(f"✅ PA Approved! Auth: {updated_pa.authorization_number}")
elif updated_pa.status == 'denied':
    print(f"❌ PA Denied: {updated_pa.denial_reason}")
```

### Example 3: List PAs for Appointment

```python
from app.models.prior_authorization import PriorAuthorization

# Get all PAs for appointment
pas = db.query(PriorAuthorization).filter(
    PriorAuthorization.appointment_id == 'appt-67890'
).all()

for pa in pas:
    print(f"PA {pa.id}: {pa.status}")
```

---

## 🐛 Troubleshooting

### Issue: "Missing payer credentials in environment"

**Solution:**
```bash
# Check environment variables are loaded
echo $PAYER_DAVINCI_TEST_AUTH_URL

# If empty, reload .env
source .env
# Or restart application to reload environment
```

### Issue: "Payer PAS endpoint not configured"

**Solution:**
```python
# Check payer exists in database
from app.models.payer import Payer
from app.database import get_db

db = next(get_db())
payer = db.query(Payer).filter(Payer.id == 'your_payer_id').first()

if not payer:
    print("❌ Payer not found in database")
elif not payer.fhir_endpoint_pas:
    print("❌ Payer PAS endpoint not configured")
    # Update payer
    payer.fhir_endpoint_pas = 'https://payer.com/fhir'
    db.commit()
```

### Issue: "401 Unauthorized" from payer

**Solution:**
```bash
# Verify credentials are correct
env | grep PAYER_

# Test auth manually
curl -X POST https://payer.com/oauth/token \
  -d "grant_type=client_credentials" \
  -d "client_id=your_client_id" \
  -d "client_secret=your_secret"
```

### Issue: Tests failing

**Solution:**
```bash
# Ensure all dependencies installed
pip install -r requirements.txt

# Check Python version (requires 3.10+)
python --version

# Run tests with verbose output
pytest tests/fhir/test_pas_service.py -vv

# Check for import errors
python -c "from app.services.pas_service import PASService; print('✅ Import successful')"
```

---

## 📝 Next Steps

### 1. Production Payer Setup

```bash
# Add production payer credentials to secrets manager
# AWS Secrets Manager example:
aws secretsmanager create-secret \
  --name pxyc/payer/bcbs_ca \
  --secret-string '{
    "auth_url": "https://api.bcbs.ca.gov/oauth/token",
    "client_id": "prod_client_id",
    "client_secret": "prod_secret"
  }'

# Update code to load from secrets manager instead of env vars
```

### 2. Frontend Integration

```javascript
// Example API call from React frontend
const submitPA = async (appointmentId) => {
  const response = await fetch('/api/prior-authorization/submit', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      patient_id: patientId,
      appointment_id: appointmentId,
      payer_id: payerId,
      service_codes: ['90834'],
      diagnosis_codes: ['F41.1']
    })
  });
  
  const pa = await response.json();
  
  if (pa.status === 'approved') {
    showAlert('✅ Prior authorization approved!');
  } else if (pa.status === 'pended') {
    showAlert('⏳ Awaiting payer review');
  } else if (pa.status === 'denied') {
    showAlert(`❌ PA denied: ${pa.denial_reason}`);
  }
};
```

### 3. Implement Epic 3.2 (CRD)

See `PHASE3_PAS_IMPLEMENTATION.md` for next steps.

---

## 📚 Documentation

- **Full Implementation Details:** `PHASE3_PAS_IMPLEMENTATION.md`
- **API Documentation:** FastAPI auto-generated docs at `/docs` when running
- **FHIR Specification:** http://hl7.org/fhir/us/davinci-pas/
- **Da Vinci PAS IG:** http://hl7.org/fhir/us/davinci-pas/STU2/

---

## ✅ Completion Checklist

- [ ] Step 1: Dependencies installed
- [ ] Step 2: Payer credentials configured
- [ ] Step 3: API router registered
- [ ] Step 4: Tests passing (12/12)
- [ ] Step 5: Da Vinci RI tested (optional)
- [ ] Verified file structure
- [ ] Verified database models
- [ ] Tested API endpoints
- [ ] Ready for Epic 3.2 (CRD)

---

**Total Setup Time:** ~5-10 minutes  
**Test Suite:** 12 tests passing  
**Production Ready:** Requires payer credentials & endpoint configuration

