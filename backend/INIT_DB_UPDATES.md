# init_db.py Updates for FHIR/DaVinci Implementation

## Summary
Updated `init_db.py` to seed the new FHIR/DaVinci database tables added for Phase 3 (PAS/CRD/DTR workflows).

## Changes Made

### 1. New Imports Added
```python
# FHIR/DaVinci models
from app.models.payer import Payer
from app.models.visit_type import VisitType
from app.models.organization import Organization
from app.models.provider import Provider
```

### 2. New Seed Functions

#### `populate_fhir_payers()`
Seeds 2 FHIR-enabled payers:
- **davinci_local**: Da Vinci Test-EHR (Local) - for local testing
- **hapi_test**: HAPI FHIR Public Test Server - for cloud testing

#### `populate_visit_types()`
Seeds 6 standard visit types with CPT mappings:
- Psychotherapy 30/45/60 minutes (90832, 90834, 90837)
- Psychiatric Diagnostic Evaluation (90791)
- Family Psychotherapy (90847)
- Group Psychotherapy (90853)

#### `populate_organizations(clinic_id)`
Seeds 1 organization per clinic:
- **pine_valley_clinic** → Pine Valley Mental Health Clinic
- **oakwood_behavioral** → Oakwood Behavioral Health Center
- **riverside_wellness** → Riverside Wellness Center
- **default_clinic** → Default Mental Health Clinic

Each includes NPI, Tax ID, address, contact info.

#### `populate_providers(clinic_id, doctor_user)`
Seeds 1 provider linked to the clinic's doctor user:
- Dr. Evelyn Marie Taylor (NPI: 9876543210)
- Clinical Psychologist (Taxonomy: 1041C0700X)
- License: PSY12345 (CA)

### 3. Integration into init_db()

The new seed functions are called in Step 7 of the `init_db()` function with:
- **Individual try-except blocks** for each table type
- **Duplicate checking** - skips existing records
- **Warning messages** instead of failures - won't break existing code
- **Clear logging** showing what was added vs skipped

## Backward Compatibility

✅ **Completely backward compatible:**
- All FHIR/DaVinci seeding is wrapped in try-except blocks
- Failures only log warnings, don't crash initialization
- Existing functionality works even if new tables are empty
- Duplicate prevention - safe to run multiple times

## Running the Update

### Option 1: Fresh Database (Recommended for Development)
```bash
cd /home/bisco/github/pxyc/backend
python init_db.py --force --clinic default_clinic
```

### Option 2: Add to Existing Database
```bash
cd /home/bisco/github/pxyc/backend
python init_db.py --clinic default_clinic
```
The script will skip existing data automatically.

### Option 3: Update All Clinics
```bash
cd /home/bisco/github/pxyc/backend
python init_db.py --clinic all
```

## New Tables Created

1. **payers** - Insurance payers with FHIR endpoints
2. **visit_types** - Service type to CPT code mappings
3. **organizations** - Healthcare facilities (clinics)
4. **providers** - Healthcare practitioners
5. **prior_authorizations** - PA request tracking (empty initially, populated at runtime)

## Verification

After running, verify the tables were seeded:

```python
from app.database import get_db_session

db = get_db_session('default_clinic')

# Check payers
from app.models.payer import Payer
payers = db.query(Payer).all()
print(f"Payers: {len(payers)}")  # Should be 2

# Check visit types
from app.models.visit_type import VisitType
vt = db.query(VisitType).all()
print(f"Visit Types: {len(vt)}")  # Should be 6

# Check organizations
from app.models.organization import Organization
orgs = db.query(Organization).filter(Organization.clinic_id == 'default_clinic').all()
print(f"Organizations: {len(orgs)}")  # Should be 1

# Check providers
from app.models.provider import Provider
provs = db.query(Provider).filter(Provider.clinic_id == 'default_clinic').all()
print(f"Providers: {len(provs)}")  # Should be 1
```

## Notes

- **Payers** and **VisitTypes** are global (not clinic-specific)
- **Organizations** and **Providers** are clinic-specific (have clinic_id)
- **PriorAuthorizations** are created dynamically when submitting PA requests
- All seed data uses test/sample values for development

## Next Steps

1. Run `python init_db.py --force --clinic default_clinic` to test
2. If successful, run for all clinics: `python init_db.py --clinic all`
3. Verify tables are populated (see Verification section)
4. Deploy to production with database migration

