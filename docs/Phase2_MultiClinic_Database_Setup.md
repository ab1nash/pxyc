# Phase 2: Multi-Clinic Database Architecture

## Overview

Phase 2 implements the **one database per clinic** paradigm as specified in the Pxyc Safety and Trust document. This provides database-level isolation for each clinic, ensuring data security and HIPAA compliance by eliminating the possibility of cross-clinic data access.

## Architecture Changes

### Key Principle
Each clinic operates on its own isolated database instance. There is **no god-tier user** and no cross-clinic access at the database level. The database connection itself provides the isolation boundary.

### Components

#### 1. Clinic Configuration (`app/clinic_config.py`)
- Manages the mapping between clinic IDs and their database configurations
- Supports multiple configuration sources:
  - JSON file (recommended for production)
  - Environment variable
  - Default configuration (auto-configured for dev/GCP)
- Provides default test clinics for development

**Default Test Clinics:**
- `pine_valley_clinic` - SQLite: `./pine_valley_clinic.db`
- `oakwood_behavioral` - SQLite: `./oakwood_behavioral.db`
- `riverside_wellness` - SQLite: `./riverside_wellness.db`
- `default_clinic` - SQLite: `./pxyc.db` (backward compatibility)

#### 2. Database Module (`app/database.py`)
- Modified to support per-clinic database connections
- Maintains a pool of engines and session makers for each clinic
- Functions now accept `clinic_id` parameter
- Backward compatible with existing code using `default_clinic`

**Key Functions:**
- `get_engine(clinic_id)` - Get or create engine for a clinic
- `get_session_maker(clinic_id)` - Get or create session maker
- `get_db_session(clinic_id)` - Get a database session
- `create_tables(clinic_id)` - Create tables for a clinic
- `drop_tables(clinic_id)` - Drop tables for a clinic

#### 3. Database Initialization (`init_db.py`)
- Updated to support clinic-specific initialization
- Can initialize individual clinics or all configured clinics
- Maintains separate sample data per clinic

**Usage:**
```bash
# Initialize a specific clinic
python init_db.py --clinic pine_valley_clinic

# Initialize all configured clinics
python init_db.py --clinic all

# Force re-initialization (drops all tables first)
python init_db.py --clinic pine_valley_clinic --force
```

#### 4. Clinic Management Script (`manage_clinics.py`)
Convenience utility for managing clinic databases.

**Commands:**
```bash
# List all configured clinics
python manage_clinics.py list

# Initialize a specific clinic
python manage_clinics.py init --clinic pine_valley_clinic

# Initialize all clinics
python manage_clinics.py init --all

# Reset a clinic (drop and recreate)
python manage_clinics.py reset --clinic pine_valley_clinic
```

## Local Development Setup

### 1. Configure Environment

The system uses default SQLite databases for each clinic automatically. No additional configuration needed for local development.

Optional: Create custom configuration in `.env`:
```bash
# Use default SQLite configuration (automatic)
# Or customize with CLINIC_DB_CONFIG_FILE or CLINIC_DB_MAPPING
```

### 2. Initialize Test Clinics

```bash
cd backend

# Initialize all test clinics
python manage_clinics.py init --all

# Or initialize specific clinics
python manage_clinics.py init --clinic pine_valley_clinic
python manage_clinics.py init --clinic oakwood_behavioral
```

### 3. Verify Setup

```bash
# List all configured clinics
python manage_clinics.py list

# Check database files
ls -lh *.db
```

You should see separate `.db` files for each clinic.

## GCP Production Setup

### 1. Create Separate Cloud SQL Databases

For each clinic, create a separate database on Cloud SQL:

```bash
# Example for creating clinic databases
gcloud sql databases create pine_valley_db --instance=pxyc-prod-2
gcloud sql databases create oakwood_db --instance=pxyc-prod-2
gcloud sql databases create riverside_db --instance=pxyc-prod-2
```


### 2. Configure Clinic Mapping

Create a `clinic_config.json` file:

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

Store this configuration securely and reference it via:
```bash
CLINIC_DB_CONFIG_FILE=/path/to/clinic_config.json
```

### 3. Initialize Clinic Databases

Using Cloud SQL Proxy:

```bash
# Start Cloud SQL Proxy
./cloud-sql-proxy --unix-socket=/tmp/cloudsql pxyc-prod:us-central1:pxyc-prod-2

# Set environment variables
export DB_SOCKET_DIR=/tmp/cloudsql
export INSTANCE_CONNECTION_NAME=pxyc-prod:us-central1:pxyc-prod-2
export DB_USER=pxyc_app_user
export DB_PASSWORD=$(gcloud secrets versions access latest --secret="another-quiet-sunday")

# Initialize each clinic
python init_db.py --clinic pine_valley_clinic
python init_db.py --clinic oakwood_behavioral
python init_db.py --clinic riverside_wellness
```

### 4. Update Deployment Script

The deployment script needs minor modifications:

```yaml
# In .github/workflows/deploy.yml, update the migrate-database job:

- name: Run Database Initialization for All Clinics
  env:
    DB_SOCKET_DIR: /tmp/cloudsql
  run: |
    export DB_PASSWORD=$(gcloud secrets versions access latest --secret="another-quiet-sunday")
    cd backend
    
    # Run migrations (if using Alembic)
    alembic upgrade head
    
    # Initialize all clinic databases
    python init_db.py --clinic all
```

## Data Isolation Verification

### Testing Database Isolation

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

Each clinic should have:
- Different user IDs (UUIDs)
- Separate admin/doctor accounts
- Isolated patient and session data

## Security Considerations

### Benefits of One DB Per Clinic

1. **Database-Level Isolation**: No possibility of SQL injection attacks accessing other clinics' data
2. **Independent Backups**: Each clinic's data can be backed up separately
3. **Compliance**: Easier to demonstrate HIPAA compliance with physical data separation
4. **Scalability**: Can migrate individual clinics to different infrastructure if needed
5. **Access Control**: Database credentials can be clinic-specific

### Important Notes

1. **No Cross-Clinic Queries**: By design, there is no way to query across clinics
2. **Clinic ID Still Stored**: Each record still contains `clinic_id` for data integrity
3. **Connection String Security**: Database passwords must be secured (Secret Manager in GCP)
4. **Future IAM Integration**: When GCIP is implemented, user authentication will determine which DB to connect to

## Migration Strategy

### From Existing Single-DB Setup

If you have existing data in a single database:

1. **Backup Current Database**
   ```bash
   # For SQLite
   cp pxyc.db pxyc_backup.db
   
   # For PostgreSQL
   pg_dump pxyc_db > backup.sql
   ```

2. **Export Data by Clinic**
   ```python
   # Create export script to separate data by clinic_id
   # This needs to be written based on your data structure
   ```

3. **Initialize New Clinic Databases**
   ```bash
   python manage_clinics.py init --all --force
   ```

4. **Import Separated Data**
   ```python
   # Import data into respective clinic databases
   ```

## Troubleshooting

### Common Issues

1. **"No database configuration found for clinic"**
   - Check that clinic is configured in `clinic_config.py`
   - Verify environment variables are set correctly
   - Run `python manage_clinics.py list` to see configured clinics

2. **"No such table" errors**
   - Database hasn't been initialized
   - Run `python manage_clinics.py init --clinic <clinic_id>`

3. **Connection errors in GCP**
   - Verify Cloud SQL Proxy is running
   - Check INSTANCE_CONNECTION_NAME is correct
   - Verify DB_PASSWORD is set from Secret Manager

### Debugging

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

Check active database connections:
```python
from app.database import _clinic_engines
print("Active engines:", list(_clinic_engines.keys()))
```

## Next Steps

This implementation completes the database isolation layer. Future phases will add:

1. **GCIP Integration** (Section 2 of Safety doc): User authentication that determines DB connection
2. **Logging** (Section 4): All data access logged to GCP
3. **Safe Harbor** (Section 5): PHI anonymization for AI training

## References

- **Phase 2 Specification**: `ignore-docs/Pxyc_ Safety and Trust.md` (Section III.1)
- **Clinic Config Module**: `backend/app/clinic_config.py`
- **Database Module**: `backend/app/database.py`
- **Management Script**: `backend/manage_clinics.py`

