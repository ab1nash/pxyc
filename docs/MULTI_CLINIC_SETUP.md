# Phase 2: Multi-Clinic Database Setup

## Overview

Phase 2 implements **one database per clinic** for HIPAA-compliant data isolation. Each clinic operates on its own isolated database instance with no possibility of cross-clinic data access at the database level.

### Key Principle
The database connection itself provides the isolation boundary. There is **no god-tier user** and no cross-clinic access possible.

---

## Quick Reference

### Common Commands

```bash
# Initialize a specific clinic
python init_db.py --clinic <clinic_id>

# Initialize all configured clinics
python init_db.py --clinic all

# Reset a clinic (⚠️ DANGER: deletes all data)
python init_db.py --clinic <clinic_id> --force

# Reset all clinics
python init_db.py --clinic all --force
```

### Default Test Clinics

For local development, these clinics are pre-configured:

| Clinic ID | Database File |
|-----------|---------------|
| `pine_valley_clinic` | `pine_valley_clinic.db` |
| `oakwood_behavioral` | `oakwood_behavioral.db` |
| `riverside_wellness` | `riverside_wellness.db` |
| `default_clinic` | `pxyc.db` (legacy) |

---

## Architecture Components

### 1. Clinic Configuration (`app/clinic_config.py`)
- Manages clinic ID to database mapping
- Supports multiple configuration sources (JSON, env vars, defaults)
- Auto-detects local dev vs GCP environment

### 2. Database Module (`app/database.py`)
- Maintains connection pool per clinic
- All functions accept `clinic_id` parameter
- Backward compatible with `default_clinic`

**Key Functions:**
```python
get_engine(clinic_id)          # Get/create engine for clinic
get_session_maker(clinic_id)   # Get/create session maker
get_db_session(clinic_id)      # Get a database session
create_tables(clinic_id)       # Create tables for clinic
drop_tables(clinic_id)         # Drop tables for clinic
```

### 3. Database Initialization (`init_db.py`)
- Initializes individual or all clinics
- Creates default users, patients, medical codes
- Supports force re-initialization

---

## Local Development Setup

### Step 1: Initialize Databases

```bash
cd backend

# Initialize all test clinics (recommended)
python init_db.py --clinic all

# Or initialize specific clinics
python init_db.py --clinic pine_valley_clinic
```

### Step 2: Verify Setup

```bash
# Check database files were created
ls -lh *.db
```

You should see:
- `pine_valley_clinic.db`
- `oakwood_behavioral.db`
- `riverside_wellness.db`
- `pxyc.db` (default_clinic)

### Step 3: Start Backend

```bash
# Activate virtual environment
source venv/bin/activate

# Start server (will connect to default_clinic by default)
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

---

## Configuration Options

Three ways to configure clinic-to-database mapping (in order of precedence):

### 1. JSON File (Recommended for Production)

```bash
export CLINIC_DB_CONFIG_FILE=/path/to/clinic_config.json
```

Example `clinic_config.json`:
```json
{
  "pine_valley_clinic": {
    "db_name": "pine_valley_db",
    "instance_connection_name": "pxyc-prod:us-central1:pxyc-prod-2",
    "db_user": "pxyc_app_user",
    "db_socket_dir": "/cloudsql",
    "db_type": "postgresql"
  },
  "oakwood_behavioral": {
    "db_name": "oakwood_db",
    "instance_connection_name": "pxyc-prod:us-central1:pxyc-prod-2",
    "db_user": "pxyc_app_user",
    "db_socket_dir": "/cloudsql",
    "db_type": "postgresql"
  }
}
```

### 2. Environment Variable

```bash
export CLINIC_DB_MAPPING='{"clinic_id": {"db_name": "...", ...}}'
```

### 3. Default Configuration (Automatic)
- **Local dev**: SQLite per clinic (auto-configured)
- **GCP**: PostgreSQL with Cloud SQL (auto-detected via `INSTANCE_CONNECTION_NAME`)

---

## GCP Production Deployment

### Pre-Deployment: Create Databases on Cloud SQL

⚠️ **IMPORTANT:** Databases must be created manually **before** deployment.

```bash
# Authenticate to GCP
gcloud auth login
gcloud config set project pxyc-prod

# Create databases for each clinic
gcloud sql databases create pine_valley_db --instance=pxyc-prod-2
gcloud sql databases create oakwood_db --instance=pxyc-prod-2
gcloud sql databases create riverside_db --instance=pxyc-prod-2
```

### Deployment Workflow

The GitHub Actions deployment workflow (`.github/workflows/deploy.yml`) automatically:

1. ✅ Builds and deploys backend Docker image
2. ✅ Deploys backend to Cloud Run
3. ✅ Builds and deploys frontend to Cloud Storage
4. ✅ Connects to Cloud SQL via proxy
5. ✅ Initializes **ALL** configured clinic databases

The deployment runs:
```bash
python init_db.py --clinic all
```

This initializes:
- All clinics configured in `clinic_config.py`
- Default admin user per clinic (username: `admin`)
- Sample doctor user per clinic (username: `drtaylor`)
- Medical codes (CPT, ICD, DSM)

### Post-Deployment Verification

```bash
# Check Cloud Run deployment
gcloud run services describe pxyc-backend-prod \
  --region=us-central1 \
  --format="value(status.url)"

# Check backend health
curl https://your-backend-url/health

# Connect to database and verify (requires Cloud SQL Proxy)
./cloud-sql-proxy --unix-socket=/tmp/cloudsql \
  pxyc-prod:us-central1:pxyc-prod-2 &

export DB_PASSWORD=$(gcloud secrets versions access latest --secret="another-quiet-sunday")
psql "host=/tmp/cloudsql/pxyc-prod:us-central1:pxyc-prod-2 \
      dbname=pine_valley_db \
      user=pxyc_app_user" \
  -c "SELECT COUNT(*) FROM users;"
```

### Required Secrets

Ensure these exist in Secret Manager:
```bash
gcloud secrets list | grep -E "another-quiet-sunday|heat-waves|moths-in-the-darkness"
```

- `another-quiet-sunday` - Database password
- `heat-waves` - Default admin password
- `moths-in-the-darkness` - Application secret key

---

## Code Examples

### Get Database Session for a Clinic

```python
from app.database import get_db_session

# Get session for specific clinic
db = get_db_session("pine_valley_clinic")
try:
    # Use the session...
    pass
finally:
    db.close()
```

### Access Clinic Configuration

```python
from app.clinic_config import get_clinic_config

config = get_clinic_config()

# List all clinics
clinics = config.get_all_clinics()

# Get database URL for a clinic
db_url = config.get_database_url("pine_valley_clinic")

# Check if clinic exists
exists = config.clinic_exists("some_clinic")
```

### Use Dependency Injection in FastAPI

```python
from fastapi import Depends
from app.database import get_db

# Future: Extract clinic_id from authenticated user
@app.get("/patients")
def list_patients(db: Session = Depends(lambda: get_db("pine_valley_clinic"))):
    # Use db...
    pass
```

### Verify Database Isolation

```python
from app.database import get_db_session
from app.repositories.user_repository import UserRepository

# Verify each clinic has separate data
for clinic in ['pine_valley_clinic', 'oakwood_behavioral']:
    db = get_db_session(clinic)
    repo = UserRepository(db)
    users = repo.get_admins(clinic)
    
    print(f"{clinic}: {len(users)} users")
    for user in users:
        print(f"  - {user.username} (ID: {user.id})")
    
    db.close()
```

---

## Troubleshooting

### "No database configuration found for clinic"
- Check clinic is configured in `clinic_config.py` or JSON config file
- Verify environment variables (`CLINIC_DB_CONFIG_FILE` or `CLINIC_DB_MAPPING`)
- Check available clinics: `python -c "from app.clinic_config import get_clinic_config; print(get_clinic_config().get_all_clinics())"`

### "No such table" errors
- Database hasn't been initialized
- Run: `python init_db.py --clinic <clinic_id>`

### Connection errors in GCP
- Verify Cloud SQL Proxy is running
- Check `INSTANCE_CONNECTION_NAME` is correct
- Verify `DB_PASSWORD` is set from Secret Manager

### Deployment fails during database initialization
- Ensure databases exist on Cloud SQL (see Pre-Deployment section)
- Check service account has Cloud SQL Client role
- Verify secrets are accessible

### Enable Debug Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Check active database connections
from app.database import _clinic_engines
print("Active engines:", list(_clinic_engines.keys()))
```

---

## Migration from Single Database

If you have existing data in a single database:

### 1. Backup Current Database
```bash
# For SQLite
cp pxyc.db pxyc_backup.db

# For PostgreSQL
pg_dump pxyc_db > backup.sql
```

### 2. Initialize New Clinic Databases
```bash
python init_db.py --clinic all --force
```

### 3. Export and Import Data by Clinic
Create a migration script to separate data by `clinic_id` and import into respective databases.

---

## Security & Compliance

### Benefits of One DB Per Clinic

1. **Database-Level Isolation**: No SQL injection risk across clinics
2. **Independent Backups**: Each clinic backed up separately
3. **HIPAA Compliance**: Physical data separation
4. **Scalability**: Can migrate individual clinics if needed
5. **Access Control**: Clinic-specific database credentials

### Important Notes

- ✅ Each clinic has completely isolated data
- ✅ No cross-clinic queries possible (by design)
- ✅ `clinic_id` still stored in records for data integrity
- ⚠️ Future: GCIP will determine DB connection from user login
- ⚠️ No cross-clinic user search (security feature)

---

## Production Checklist

Before deploying to production:

- [ ] All clinic databases created on Cloud SQL
- [ ] Secrets exist and are accessible
- [ ] Service account has Cloud SQL Client role
- [ ] Clinic configuration verified
- [ ] Backup strategy in place for each database
- [ ] Monitoring/alerting configured
- [ ] CORS origins updated for production domains
- [ ] Environment variables set in Cloud Run

---

## Next Steps

This implementation completes the database isolation layer (Phase 2). Future phases:

1. **GCIP Integration**: User authentication determines DB connection
2. **Logging Infrastructure**: All data access logged to GCP
3. **Safe Harbor**: PHI anonymization for AI training

---

## References

- **Phase 2 Specification**: `ignore-docs/Pxyc_ Safety and Trust.md` (Section III.1)
- **Clinic Config Module**: `backend/app/clinic_config.py`
- **Database Module**: `backend/app/database.py`
- **Init Script**: `backend/init_db.py`
- **Deployment Script**: `.github/workflows/deploy.yml`

