# Quick Start Checklist - Da Vinci RI Setup

**Goal:** Get PA testing working with Da Vinci test-ehr  
**Time:** ~15 minutes  
**Date:** October 25, 2025  
**Source:** https://github.com/HL7-DaVinci

---

The Da Vinci project uses **separate repositories** for each component. The main one we need is [**test-ehr**](https://github.com/HL7-DaVinci/test-ehr).

---

## ✅ Your Action Items (In Order)

### □ Step 1: Install Java & Maven

```bash
# Check if installed
java -version  # Need Java 11+
mvn -version   # Need Maven 3.6+

# If missing:
sudo apt update
sudo apt install openjdk-17-jdk maven

# Verify
java -version
mvn -version
```

**Expected:** Java 11+ and Maven 3.6+

---

### □ Step 2: Clone Da Vinci test-ehr Repository

```bash
cd ~
mkdir davinci && cd davinci
git clone https://github.com/HL7-DaVinci/test-ehr.git
cd test-ehr

# Check what's there
ls -la
```

**Expected output:** Files including `pom.xml` (Maven project)

---

### □ Step 3: Build test-ehr

```bash
cd ~/davinci/test-ehr

# Build with Maven (first time: ~5 minutes)
mvn clean install

# Wait for build to complete
```

**Expected:** `BUILD SUCCESS` message

**If build fails:** See Troubleshooting section below

---

### □ Step 4: Start test-ehr Server

```bash
# Start on port 8080
cd ~/davinci/test-ehr
mvn spring-boot:run

# Server will start (keep this terminal open)
```

**Expected output:**
```
[INFO] Started Spring Server
[INFO] Started ServerConnector@xxxxx{HTTP/1.1, (http/1.1)}{0.0.0.0:8080}
```

**Keep this terminal running** - Server must stay active for testing

---

### □ Step 5: Verify test-ehr is Running

**In a NEW terminal:**

```bash
# Test FHIR metadata endpoint
curl http://localhost:8080/fhir/metadata

# Should return JSON with "resourceType": "CapabilityStatement"
```

**If you see JSON with "CapabilityStatement"** ✅ Server is working!

---

### □ Step 6: Configure Pxyc

```bash
cd /home/bisco/github/pxyc/backend

# Copy environment config
cp env.pas.example .env

# Verify credentials are set
cat .env | grep DAVINCI

# Should show:
# PAYER_DAVINCI_RI_AUTH_URL=http://localhost:8080/oauth/token
# PAYER_DAVINCI_RI_CLIENT_ID=test_client
# PAYER_DAVINCI_RI_CLIENT_SECRET=test_secret
```

---

### □ Step 7: Initialize Database (includes payers, visit types, organizations, providers)

```bash
cd /home/bisco/github/pxyc/backend
python init_db.py --clinic default_clinic
```

**Expected output:**
```
======================================================================
Setting Up Da Vinci RI Test Payer
======================================================================

✅ Created Da Vinci RI payer: davinci_ri
   Name: Da Vinci Reference Implementation
   PAS Endpoint: http://localhost:8080/fhir

======================================================================
✅ Da Vinci RI Payer Setup Complete!
======================================================================
```

---

### □ Step 8: Register PA Router

**Add to `main.py`:**
```python
from app.api.routers import register_routers
register_routers(app)
```

Or manually:
```python
from app.api.prior_authorization import router as pa_router
app.include_router(pa_router, prefix="/api/prior-authorization", tags=["Prior Authorization"])
```

---

### □ Step 9: Start Pxyc Backend

```bash
cd /home/bisco/github/pxyc/backend

# Start your backend server (however you normally do it)
# Example:
# uvicorn main:app --reload --port 8000
```

**Keep this terminal running** - Server must stay active

---

### □ Step 10: Test PA Submission

**In a NEW terminal:**

```bash
curl -X POST http://localhost:8001/api/prior-authorization/submit \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "test-patient-1",
    "appointment_id": "test-appt-1",
    "payer_id": "davinci_ri",
    "service_codes": ["90834"],
    "diagnosis_codes": ["F41.1"]
  }'
```

**Expected response:**
```json
{
  "id": "pa-uuid-here",
  "appointment_id": "test-appt-1",
  "payer_id": "davinci_ri",
  "status": "approved",
  "authorization_number": "AUTH-...",
  "expiration_date": "2026-10-25",
  "denial_reason": null
}
```

---

## 🎉 Success!

If you got a 200 response with `"status": "approved"`, **everything is working!**

---

## 🐛 Troubleshooting

### Issue: `mvn: command not found`

**Solution:**
```bash
sudo apt update
sudo apt install maven
mvn -version
```

---

### Issue: `java: command not found`

**Solution:**
```bash
sudo apt install openjdk-17-jdk
java -version
```

---

### Issue: Maven build fails with dependency errors

**Solution:**
```bash
# Clear Maven cache
rm -rf ~/.m2/repository

# Rebuild
cd ~/davinci/test-ehr
mvn clean install -U
```

---

### Issue: `Port 8080 already in use`

**Solution:**
```bash
# Find what's using port 8080
sudo lsof -i :8080

# Kill that process, or use different port:
mvn spring-boot:run -Dspring-boot.run.arguments=--server.port=8081

# Then update .env:
PAYER_DAVINCI_RI_PAS_ENDPOINT=http://localhost:8081/fhir
```

---

### Issue: `Connection refused to localhost:8080`

**Cause:** test-ehr server not running

**Solution:**
```bash
# Check if server is running
ps aux | grep java

# If not running, start it:
cd ~/davinci/test-ehr
mvn spring-boot:run -Dspring-boot.run.arguments=--server.port=8080
```

---

### Issue: `Payer PAS endpoint not configured`

**Cause:** Payer not in database

**Solution:**
```bash
cd /home/bisco/github/pxyc/backend
python init_db.py --clinic default_clinic
```

---

### Issue: Build succeeds but server won't start

**Solution:**
```bash
# Check Java version (needs 11+)
java -version

# Try different run command
cd ~/davinci/test-ehr
java -jar target/test-ehr-*.jar

# Or check the test-ehr README for correct command
cat ~/davinci/test-ehr/README.md
```

---

### Issue: PA submission returns 400/500 error

**Possible causes:**
1. test-ehr may not support `$submit` operation
2. FHIR bundle validation errors
3. Auth issues

**Solution:**
```bash
# Check test-ehr logs for errors
# (in the terminal where test-ehr is running)

# Test basic FHIR operations first:
curl http://localhost:8080/fhir/Patient

# Check if PAS operations are supported:
curl http://localhost:8080/fhir/metadata | grep -i "claim"
```

---

## 📝 Terminal Layout

You'll need **3 terminals** running simultaneously:

```
Terminal 1: test-ehr Server
├─ cd ~/davinci/test-ehr
└─ mvn spring-boot:run -Dspring-boot.run.arguments=--server.port=8080

Terminal 2: Pxyc Backend
├─ cd /home/bisco/github/pxyc/backend
└─ uvicorn main:app --reload

Terminal 3: Testing/Commands
└─ curl commands to test PA submission
```

---

## 🔄 Daily Usage

**Starting test-ehr:**
```bash
cd ~/davinci/test-ehr
mvn spring-boot:run -Dspring-boot.run.arguments=--server.port=8080
```

**Starting Pxyc:**
```bash
cd /home/bisco/github/pxyc/backend
# Your startup command
```

**Testing PA:**
```bash
curl -X POST http://localhost:8000/api/prior-authorization/submit \
  -H "Content-Type: application/json" \
  -d '{"patient_id":"p1","appointment_id":"a1","payer_id":"davinci_ri","service_codes":["90834"],"diagnosis_codes":["F41.1"]}'
```

**Stopping:**
- test-ehr: Press `Ctrl+C` in Terminal 1
- Pxyc: Press `Ctrl+C` in Terminal 2

---

## 🎯 Alternative: Use Public HAPI Server

**Don't want to setup Java?** Use the public HAPI FHIR test server:

```bash
# Update .env
PAYER_DAVINCI_RI_PAS_ENDPOINT=http://hapi.fhir.org/baseR4
PAYER_DAVINCI_RI_AUTH_URL=none
PAYER_DAVINCI_RI_CLIENT_ID=none
PAYER_DAVINCI_RI_CLIENT_SECRET=none

# Re-run database initialization
python init_db.py --clinic default_clinic

# Test PA submission (may not support $submit)
curl -X POST http://localhost:8000/api/prior-authorization/submit ...
```

**Pros:** No setup required  
**Cons:** May not support PAS-specific operations

---

## 📚 More Information

- **DAVINCI_SETUP_GUIDE.md** - Complete guide with all options
- **START_HERE.md** - Quick overview
- **test-ehr README:** https://github.com/HL7-DaVinci/test-ehr/blob/master/README.md

---

## ✅ Completion Checklist Summary

- [ ] Java 11+ installed
- [ ] Maven installed
- [ ] test-ehr cloned
- [ ] test-ehr built successfully (`mvn clean install`)
- [ ] test-ehr running on port 8080
- [ ] FHIR metadata endpoint responds
- [ ] Pxyc `.env` file configured
- [ ] Payer created in database
- [ ] PA router registered in `main.py`
- [ ] Pxyc backend running
- [ ] Test PA submission successful

**All checked? You're ready to develop! 🚀**

---

**Time Estimate:** 15 minutes (plus Maven download time)  
**Difficulty:** Medium (Java/Maven required)  
**Recommended:** Yes - most reliable setup
