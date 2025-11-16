# FHIR Models Database Migration Guide

## Overview
This migration adds 5 new tables to support FHIR/Da Vinci integration:
- `organizations` - Healthcare facilities
- `providers` - Healthcare practitioners  
- `payers` - Insurance payers with FHIR endpoints
- `visit_types` - Service type mappings
- `prior_authorizations` - PA workflow tracking

---

## Quick Start

### 1. Run Migration
```bash
cd /home/bisco/github/pxyc/backend
alembic upgrade head
```

### 2. Verify Tables
```bash
python tests/helpers/verify_fhir_tables.py
```

---

## Migration Details

### File: `migrations/versions/add_fhir_models_001.py`
- Revision ID: `001_fhir_models`
- Creates all 5 FHIR tables with proper indexes
- Includes comments for foreign key relationships

### Tables Created

#### 1. organizations
- Primary key: `id` (UUID/String)
- Unique index on `npi` (National Provider Identifier)
- Stores clinic/hospital information

#### 2. providers
- Primary key: `id` (UUID/String)
- Unique index on `npi`
- Links to `users` table (commented FK)

#### 3. payers
- Primary key: `id` (UUID/String)
- Stores FHIR endpoints for CRD, DTR, PAS
- JSON fields for workflows and pre-auth requirements

#### 4. visit_types
- Primary key: `id` (UUID/String)
- Maps service names to CPT codes
- Tracks pre-authorization requirements

#### 5. prior_authorizations
- Primary key: `id` (UUID/String)
- Tracks PA lifecycle (draft → submitted → approved/denied)
- Stores FHIR request/response bundles as JSON
- Links to patient, payer, and appointment

---

## Multi-Clinic Support

If you have multiple clinic databases, run migration for each:

```bash
# For each clinic database
SQLALCHEMY_DATABASE_URL=sqlite:///pine_valley_clinic.db alembic upgrade head
SQLALCHEMY_DATABASE_URL=sqlite:///riverside_wellness.db alembic upgrade head
SQLALCHEMY_DATABASE_URL=sqlite:///oakwood_behavioral.db alembic upgrade head
```

Or use the helper script:
```bash
python run_fhir_migration.py
```

---

## Rollback

To remove FHIR tables:
```bash
alembic downgrade -1
```

---

## Next Steps After Migration

### 1. Seed Data (Optional)
Create initial records:
```python
from app.models import Organization, Provider, Payer, VisitType

# Example organization
org = Organization(
    clinic_id="your-clinic-id",
    name="Your Clinic Name",
    npi="1234567890",
    tax_id="12-3456789"
)
```

### 2. Update Models __init__.py
Already done! New models exported in:
```python
from .organization import Organization
from .provider import Provider
from .payer import Payer
from .visit_type import VisitType
from .prior_authorization import PriorAuthorization
```

### 3. Test with FHIR Builders
```python
from app.fhir.builders import PatientBuilder, OrganizationBuilder

# Use builders to create FHIR resources
builder = OrganizationBuilder()
fhir_org = builder.build(org)
```

---

## Troubleshooting

### "Table already exists" error
Tables might exist from previous manual creation:
```bash
# Drop tables manually
sqlite3 pxyc.db "DROP TABLE IF EXISTS organizations;"
# etc...

# Then run migration
alembic upgrade head
```

### Migration not found
Check that `migrations/versions/` directory exists:
```bash
ls -la migrations/versions/
```

### Foreign key constraints
Commented out in migration to avoid circular dependencies.
Add after all tables exist:
```sql
-- In organizations
ALTER TABLE providers ADD FOREIGN KEY (user_id) REFERENCES users(id);

-- In prior_authorizations
ALTER TABLE prior_authorizations ADD FOREIGN KEY (payer_id) REFERENCES payers(id);
ALTER TABLE prior_authorizations ADD FOREIGN KEY (appointment_id) REFERENCES sessions(id);
```

---

## Verification Query

Check all tables and row counts:
```sql
SELECT 
    name,
    (SELECT COUNT(*) FROM organizations) as org_count,
    (SELECT COUNT(*) FROM providers) as provider_count,
    (SELECT COUNT(*) FROM payers) as payer_count,
    (SELECT COUNT(*) FROM visit_types) as visit_type_count,
    (SELECT COUNT(*) FROM prior_authorizations) as pa_count
FROM sqlite_master 
WHERE type='table' AND name IN (
    'organizations', 'providers', 'payers', 'visit_types', 'prior_authorizations'
);
```

---

## Migration History

| Revision | Description | Date |
|----------|-------------|------|
| 001_fhir_models | Add FHIR integration tables | 2025-10-25 |

---

## See Also
- `DATA_MODEL_ARCHITECTURE.md` - Model design decisions
- `PHASE1_PHASE2_COMPLETE.md` - Implementation summary
- `app/models/` - Model definitions

