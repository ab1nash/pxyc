# 🚀 START HERE - Da Vinci PAS Testing Setup

**Status:** Phase 3 Epic 3.1 (PAS) Implementation Complete  
**Test Bed:** Da Vinci Reference Implementation  
**Official Repos:** https://github.com/HL7-DaVinci

---

## ⚡ Quick Start (9 Steps)

### 1️⃣ Check Docker

```bash
docker --version && docker-compose --version
```

**If missing:** `sudo apt install docker.io docker-compose`

---

### 2️⃣ Clone Da Vinci Repositories

We need 3 repositories for full PAS testing:

```bash
cd ~
mkdir davinci && cd davinci

# 1. Prior Auth Server (PAS operations)
git clone git@github.com:HL7-DaVinci/prior-auth.git

# 2. Test EHR (FHIR server + CRD/DTR support)
git clone git@github.com:HL7-DaVinci/test-ehr.git

# 3. Payer Server (handles PAS, CRD, DTR)
git clone https://github.com/HL7-DaVinci/br-payer.git
```

---

### 3️⃣ Start test-ehr Server

```bash
cd ~/github/davinci/test-ehr

# Build and run (Java/Maven project)
mvn clean install
mvn spring-boot:run

# Keep this terminal running
```

For PAS server (after install)
```bash
cd ~/github/davinci/prior-auth && ./gradlew bootRun
```

**Note:** Java/Maven required. This starts a FHIR R4 server on port 8080.

---

### 4️⃣ Verify FHIR Server Works

```bash
curl http://localhost:8080/fhir/metadata
```

**Should return:** JSON with `"resourceType": "CapabilityStatement"`

---

### 5️⃣ Configure Pxyc

```bash
cd /home/bisco/github/pxyc/backend
cp env.pas.example .env
```

---

### 6️⃣ Initialize Database (includes payers, visit types, organizations, providers)

```bash
cd /home/bisco/github/pxyc/backend
python init_db.py --clinic default_clinic
```

---

### 7️⃣ Register Router

**Add to `main.py`:**
```python
from app.api.routers import register_routers
register_routers(app)
```

---

### 8️⃣ Start Backend

```bash
# Start your Pxyc backend server
```

---

### 9️⃣ Test PA

```bash
curl -X POST http://localhost:8000/api/prior-authorization/submit \
  -H "Content-Type: application/json" \
  -d '{"patient_id":"p1","appointment_id":"a1","payer_id":"davinci_ri","service_codes":["90834"],"diagnosis_codes":["F41.1"]}'
```

---

## 🔍 Da Vinci Repositories Explained

Based on [HL7-DaVinci GitHub](https://github.com/HL7-DaVinci):

| Repository | Purpose | Tech Stack | Needed For |
|------------|---------|------------|------------|
| **[test-ehr](https://github.com/HL7-DaVinci/test-ehr)** | HAPI FHIR server + CRD/DTR | Java | ✅ FHIR server |
| **[prior-auth](https://github.com/HL7-DaVinci/prior-auth)** | PAS Reference Implementation | Java | ✅ PAS testing |
| **[CRD](https://github.com/HL7-DaVinci/CRD)** | Coverage Requirements Discovery | Java | Epic 3.2 |
| **[dtr](https://github.com/HL7-DaVinci/dtr)** | Documentation Templates & Rules | JavaScript | Epic 3.3 |
| ~~[br-payer](https://github.com/HL7-DaVinci/br-payer)~~ | Empty repo (README only) | - | ❌ Not usable |

---

## 📚 Documentation

- **DAVINCI_SETUP_GUIDE.md** - Complete step-by-step guide (UPDATED)
- **QUICK_START_CHECKLIST.md** - Detailed checklist (UPDATED)
- **FHIR_TESTING_SETUP.md** - FHIR testing guide

---

## 🆘 Alternative: Use Public HAPI Server

**Don't want to setup Java projects?** Use the public HAPI FHIR test server:

```bash
# Update .env
PAYER_DAVINCI_RI_PAS_ENDPOINT=http://hapi.fhir.org/baseR4

# No auth needed for public server
PAYER_DAVINCI_RI_AUTH_URL=none
```

**Pros:** No setup required  
**Cons:** Not PAS-specific, may not support `$submit` operation

---

**Time to complete:** ~30 minutes (Java builds take time)

**Next:** Read DAVINCI_SETUP_GUIDE.md for detailed instructions ⬇️
