# Da Vinci Reference Implementation Setup Guide

**Test Bed:** Da Vinci RI (Official HL7 Test Servers)  
**Purpose:** Test PAS implementation without real payer contracts  
**Source:** https://github.com/HL7-DaVinci  
**Date:** October 25, 2025

---

## 🔍 Understanding Da Vinci Repositories

The Da Vinci project has **separate repositories** for each component, not one unified `burden-reduction` repo:

### Core Repositories ([GitHub](https://github.com/HL7-DaVinci))

1. **[test-ehr](https://github.com/HL7-DaVinci/test-ehr)** (7 ⭐) ✅
   - HAPI FHIR server with CRD and DTR support
   - Acts as the EHR/provider side
   - Tech: Java/HAPI FHIR
   - **Status:** Active, has code

2. **[prior-auth](https://github.com/HL7-DaVinci/prior-auth)** (28 ⭐) ✅
   - Da Vinci Prior Authorization Reference Implementation
   - Handles PAS `$submit` and `$inquire` operations
   - Tech: Java/Spring Boot
   - **Status:** Active, has code

3. ~~**[br-payer](https://github.com/HL7-DaVinci/br-payer)**~~ ❌
   - **Status:** Empty repo (README only, no code)
   - **Not usable for testing**

4. **[CRD](https://github.com/HL7-DaVinci/CRD)** (35 ⭐)
   - Coverage Requirements Discovery
   - For Epic 3.2
   - Tech: Java

5. **[dtr](https://github.com/HL7-DaVinci/dtr)** (18 ⭐)
   - Documentation Templates & Rules
   - SMART on FHIR Application
   - For Epic 3.3
   - Tech: JavaScript/React

---

## 📋 Prerequisites

### Required

✅ **Java Development Kit (JDK) 11+**
```bash
# Check Java version
java -version

# If missing:
sudo apt install openjdk-17-jdk
```

✅ **Maven**
```bash
# Check Maven
mvn -version

# If missing:
sudo apt install maven
```

✅ **Git**
```bash
git --version
```

### Optional (for Docker-based setup)

✅ **Docker & Docker Compose**
```bash
docker --version
docker-compose --version

# If missing:
sudo apt install docker.io docker-compose
```

---

## 🚀 Setup Options

You have **3 options** for testing PAS:

### Option 1: Public HAPI Server (Simplest - 2 Minutes)

**Pros:** No setup required  
**Cons:** May not support PAS-specific operations

```bash
# Just update your .env
PAYER_DAVINCI_RI_PAS_ENDPOINT=http://hapi.fhir.org/baseR4
PAYER_DAVINCI_RI_AUTH_URL=none
```

### Option 2: test-ehr (Medium - 15 Minutes)

**Pros:** Full FHIR R4 support, CRD/DTR ready  
**Cons:** Java build required

See **Setup: test-ehr** below ⬇️

### Option 3: test-ehr + prior-auth (Advanced - 30+ Minutes)

**Pros:** Full PAS testing with real operations  
**Cons:** Two Java projects to build and run

See **Setup: Full Stack** below ⬇️

**Note:** br-payer is empty, so we use test-ehr + prior-auth instead

---

## 🛠️ Setup: test-ehr (Recommended for PAS)

### Step 1: Clone Repository

```bash
cd ~
mkdir davinci && cd davinci
git clone https://github.com/HL7-DaVinci/test-ehr.git
cd test-ehr
```

### Step 2: Build Project

```bash
# Build with Maven
mvn clean install

# This will:
# - Download dependencies (~5 minutes first time)
# - Compile Java code
# - Run tests
# - Package JAR file
```

**Expected:** Build should complete with `BUILD SUCCESS`

### Step 3: Start Server

```bash
# Start on port 8080
mvn spring-boot:run -Dspring-boot.run.arguments=--server.port=8080

# Or use Spring Boot with JAR:
# java -jar target/test-ehr-*.jar --server.port=8080
```

**Expected output:**
```
Started Application in X.XXX seconds (JVM running for X.XXX)
Server is running on port 8080
```

### Step 4: Verify Server

```bash
# In another terminal:
curl http://localhost:8080/fhir/metadata

# Should return FHIR CapabilityStatement
```

### Step 5: Keep Running

Leave this terminal open with the server running. Continue setup in a new terminal.

---

## 🛠️ Setup: Full Stack (Advanced)

For complete PAS testing with PAS operations:

### Step 1: Clone Repositories

```bash
cd ~
mkdir davinci && cd davinci

# Clone each component
git clone https://github.com/HL7-DaVinci/test-ehr.git
git clone https://github.com/HL7-DaVinci/prior-auth.git

# Note: br-payer is empty (just README), skip it
```

### Step 2: Build Each Project

```bash
# Build test-ehr (FHIR server)
cd ~/davinci/test-ehr
mvn clean install

# Build prior-auth (PAS server)
cd ~/davinci/prior-auth
mvn clean install
```

### Step 3: Start Services (Different Terminals)

**Terminal 1 - FHIR Server:**
```bash
cd ~/davinci/test-ehr
mvn spring-boot:run -Dspring-boot.run.arguments=--server.port=8080
```

**Terminal 2 - PAS Server:**
```bash
cd ~/davinci/prior-auth
# Check README for run instructions
# Usually: mvn spring-boot:run or java -jar target/*.jar
```

### Step 4: Verify All Services

```bash
# Test FHIR server
curl http://localhost:8080/fhir/metadata

# Test PAS server (port varies - check prior-auth README)
curl http://localhost:9090/fhir/metadata  # Example port
```

**Note:** br-payer is not available (empty repo)

---

## ⚙️ Configure Pxyc

### Step 1: Copy Environment Config

```bash
cd /home/bisco/github/pxyc/backend
cp env.pas.example .env
```

### Step 2: Update Endpoints

**Edit `.env`** based on your setup:

```bash
# For test-ehr only (Option 2):
PAYER_DAVINCI_RI_PAS_ENDPOINT=http://localhost:8080/fhir
PAYER_DAVINCI_RI_AUTH_URL=http://localhost:8080/oauth/token
PAYER_DAVINCI_RI_CLIENT_ID=test_client
PAYER_DAVINCI_RI_CLIENT_SECRET=test_secret

# For full stack (Option 3):
# Adjust ports based on actual services
PAYER_DAVINCI_RI_PAS_ENDPOINT=http://localhost:9090/fhir
PAYER_DAVINCI_RI_AUTH_URL=http://localhost:9090/oauth/token
```

### Step 3: Setup Payer in Database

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

### Step 4: Register PA Router

Add to `main.py`:
```python
from app.api.routers import register_routers
register_routers(app)
```

---

## 🧪 Test PA Submission

### Step 1: Start Pxyc Backend

```bash
cd /home/bisco/github/pxyc/backend
# Start your server (uvicorn, etc.)
```

### Step 2: Submit Test PA

```bash
curl -X POST http://localhost:8000/api/prior-authorization/submit \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "test-patient-1",
    "appointment_id": "test-appt-1",
    "payer_id": "davinci_ri",
    "service_codes": ["90834"],
    "diagnosis_codes": ["F41.1"]
  }'
```

### Step 3: Expected Response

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

## 🐛 Troubleshooting

### Issue: "mvn: command not found"

**Solution:**
```bash
sudo apt update
sudo apt install maven

# Verify
mvn -version
```

### Issue: "Java version not compatible"

**Solution:**
```bash
# Check required Java version in pom.xml
cat pom.xml | grep java.version

# Install correct version
sudo apt install openjdk-17-jdk

# Set as default
sudo update-alternatives --config java
```

### Issue: "Port 8080 already in use"

**Solution:**
```bash
# Find what's using the port
sudo lsof -i :8080

# Kill the process or use different port:
mvn spring-boot:run -Dspring-boot.run.arguments=--server.port=8081
```

### Issue: "Build fails with dependency errors"

**Solution:**
```bash
# Clear Maven cache
rm -rf ~/.m2/repository

# Rebuild
mvn clean install -U
```

### Issue: "Connection refused to localhost:8080"

**Cause:** FHIR server not running

**Solution:**
```bash
# Check if server is running
ps aux | grep java

# If not running, start it:
cd ~/davinci/test-ehr
mvn spring-boot:run -Dspring-boot.run.arguments=--server.port=8080
```

### Issue: "PAS $submit operation not supported"

**Cause:** test-ehr may not have full PAS operations

**Solution:** Use full stack setup with `prior-auth` server, or test with basic FHIR operations first.

---

## 📊 Architecture

### Option 2: test-ehr Only

```
┌─────────────────────────────────────┐
│      Your Pxyc Application          │
│      (localhost:8000)                │
│                                      │
│  • PASService                        │
│  • FHIR Bundle Builder               │
│  • SMART Auth Client                 │
└──────────────┬──────────────────────┘
               │
               │ HTTP POST
               │ /Claim/$submit
               │
               ▼
┌─────────────────────────────────────┐
│         test-ehr                     │
│      (localhost:8080)                │
│                                      │
│  • HAPI FHIR Server                  │
│  • FHIR R4 Support                   │
│  • CRD/DTR Ready                     │
│  • May not have PAS operations       │
└─────────────────────────────────────┘
```

### Option 3: Full Stack

```
┌────────────────────────┐
│    Your Pxyc App       │
│    (localhost:8000)    │
└────────┬───────────────┘
         │
         ├──────────────────┐
         │                  │
         ▼                  ▼
┌─────────────────┐  ┌──────────────────┐
│   test-ehr      │  │   prior-auth     │
│  (port 8080)    │  │   (port 9090)    │
│                 │  │                  │
│  • FHIR Server  │  │  • PAS $submit   │
│  • Patient Data │  │  • PAS $inquire  │
└─────────────────┘  └────────┬─────────┘
                              │
                              ▼
                     ┌──────────────────┐
                     │    br-payer      │
                     │   (port 9091)    │
                     │                  │
                     │  • Payer Logic   │
                     │  • ClaimResponse │
                     └──────────────────┘
```

---

## 📚 Additional Resources

### Da Vinci Documentation

- **GitHub Organization:** https://github.com/HL7-DaVinci
- **PAS IG:** http://hl7.org/fhir/us/davinci-pas/
- **CRD IG:** http://hl7.org/fhir/us/davinci-crd/
- **DTR IG:** http://hl7.org/fhir/us/davinci-dtr/

### Repository-Specific READMEs

- **prior-auth:** https://github.com/HL7-DaVinci/prior-auth/blob/master/README.md
- **test-ehr:** https://github.com/HL7-DaVinci/test-ehr/blob/master/README.md
- **br-payer:** https://github.com/HL7-DaVinci/br-payer/blob/master/README.md

### Pxyc Documentation

- **START_HERE.md** - Quick start guide
- **QUICK_START_CHECKLIST.md** - Detailed checklist
- **PHASE3_PAS_IMPLEMENTATION.md** - Full technical docs

---

## 🎯 Recommended Path

Based on your needs:

### Just Testing Basic PAS Flow
→ **Use test-ehr** (Option 2)
- Quickest to setup
- Full FHIR server
- Good for development

### Need Full PAS Validation
→ **Use Full Stack** (Option 3)
- Complete PAS operations
- Real payer responses
- Production-like testing

### Just Want Something Working Now
→ **Use Public HAPI** (Option 1)
- No setup
- Start coding immediately
- Limited PAS support

---

## 📝 Summary

**Setup Time:** 
- Option 1 (HAPI): 2 minutes
- Option 2 (test-ehr): 15 minutes
- Option 3 (Full Stack): 30+ minutes

**Dependencies:**
- Option 1: None
- Option 2: Java 11+, Maven
- Option 3: Java 11+, Maven, multiple terminals

**Best for:**
- Option 1: Quick prototyping
- Option 2: Development & testing (RECOMMENDED)
- Option 3: Pre-production validation

---

## ✅ Quick Start Commands

**For test-ehr (Recommended):**
```bash
# 1. Clone
cd ~ && mkdir davinci && cd davinci
git clone https://github.com/HL7-DaVinci/test-ehr.git
cd test-ehr

# 2. Build
mvn clean install

# 3. Run
mvn spring-boot:run -Dspring-boot.run.arguments=--server.port=8080

# 4. Test (new terminal)
curl http://localhost:8080/fhir/metadata

# 5. Configure Pxyc
cd /home/bisco/github/pxyc/backend
cp env.pas.example .env
python init_db.py --clinic default_clinic

# 6. Test PA
curl -X POST http://localhost:8000/api/prior-authorization/submit \
  -H "Content-Type: application/json" \
  -d '{"patient_id":"p1","appointment_id":"a1","payer_id":"davinci_ri","service_codes":["90834"],"diagnosis_codes":["F41.1"]}'
```

---

**Ready to start? Choose your option and follow the setup!** 🚀
