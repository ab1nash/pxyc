# Quick Reference: Clinic Database Management

## TL;DR

**Phase 2 Implementation**: One database per clinic for HIPAA-compliant data isolation.

## Quick Commands

```bash
# List all configured clinics
python manage_clinics.py list

# Initialize a new clinic
python manage_clinics.py init --clinic <clinic_id>

# Initialize all clinics at once
python manage_clinics.py init --all

# Reset a clinic (DANGER: deletes all data)
python manage_clinics.py reset --clinic <clinic_id>

# Standard init_db.py also works
python init_db.py --clinic <clinic_id>
python init_db.py --clinic all
python init_db.py --clinic <clinic_id> --force
```

## Default Test Clinics

For local development, these clinics are pre-configured:

| Clinic ID | Database File |
|-----------|---------------|
| `pine_valley_clinic` | `pine_valley_clinic.db` |
| `oakwood_behavioral` | `oakwood_behavioral.db` |
| `riverside_wellness` | `riverside_wellness.db` |
| `default_clinic` | `pxyc.db` (legacy) |

## Code Examples

### Get a database session for a specific clinic

```python
from app.database import get_db_session

# Get session for specific clinic
db = get_db_session("pine_valley_clinic")
# Use the session...
db.close()
```

### Access clinic configuration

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

### Use dependency injection in FastAPI (for future use)

```python
from fastapi import Depends
from app.database import get_db

# This will need to be modified to extract clinic_id from the authenticated user
@app.get("/patients")
def list_patients(db: Session = Depends(lambda: get_db("pine_valley_clinic"))):
    # Use db...
    pass
```

## GCP Configuration

For Cloud SQL, databases must be created manually:

```bash
# Create separate databases on Cloud SQL
gcloud sql databases create pine_valley_db --instance=pxyc-prod-2
gcloud sql databases create oakwood_db --instance=pxyc-prod-2
```

The system auto-detects GCP environment via `INSTANCE_CONNECTION_NAME`.

## Configuration Options

Three ways to configure clinic-to-database mapping (in order of precedence):

1. **JSON File** (recommended for production)
   ```bash
   CLINIC_DB_CONFIG_FILE=/path/to/config.json
   ```

2. **Environment Variable**
   ```bash
   CLINIC_DB_MAPPING='{"clinic_id": {"db_name": "...", ...}}'
   ```

3. **Default Configuration** (automatic)
   - Local dev: SQLite per clinic
   - GCP: PostgreSQL with env vars

## Important Notes

- ✅ Each clinic has completely isolated data
- ✅ No cross-clinic queries possible
- ✅ `clinic_id` still stored in records for data integrity
- ⚠️ When IAM is implemented, login will determine which DB to connect to
- ⚠️ No cross-clinic user search (by design)

## Full Documentation

See `docs/Phase2_MultiClinic_Database_Setup.md` for complete details.

