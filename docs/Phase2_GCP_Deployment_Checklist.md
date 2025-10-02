# Phase 2 GCP Deployment Checklist

## Pre-Deployment: Manual Database Setup

**⚠️ IMPORTANT:** With Phase 2 multi-clinic architecture, databases must be created manually on GCP Cloud SQL **before** running the deployment workflow.

### Step 1: Create Clinic Databases on Cloud SQL

For each clinic you plan to deploy, create a separate database:

```bash
# Authenticate to GCP
gcloud auth login
gcloud config set project pxyc-prod

# Create databases for each clinic
gcloud sql databases create pine_valley_db \
  --instance=pxyc-prod-2

gcloud sql databases create oakwood_db \
  --instance=pxyc-prod-2

gcloud sql databases create riverside_db \
  --instance=pxyc-prod-2

# Legacy database (if keeping for backward compatibility)
# Should already exist: pxyc_db
```

### Step 2: Configure Clinic Mapping (Optional)

**Option A:** Use default configuration (recommended for initial deployment)
- The system will auto-detect Cloud SQL and use environment variables
- Default clinic-to-DB mapping is configured in `backend/app/clinic_config.py`
- Uses databases you created above

**Option B:** Use custom JSON configuration (for advanced setups)
1. Create a `clinic_config.json` file
2. Store it in Secret Manager or mount as a volume
3. Set `CLINIC_DB_CONFIG_FILE` environment variable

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

### Step 3: Verify Secrets

Ensure these secrets exist in Secret Manager:
```bash
gcloud secrets list | grep -E "another-quiet-sunday|heat-waves|moths-in-the-darkness"
```

Required secrets:
- `another-quiet-sunday` - Database password
- `heat-waves` - Default admin password
- `moths-in-the-darkness` - Application secret key

## Deployment Workflow

### Automatic Steps (via GitHub Actions)

When you push to `prod` branch or trigger manually, the workflow will:

1. ✅ Build and deploy backend Docker image
2. ✅ Deploy backend to Cloud Run
3. ✅ Build and deploy frontend to Cloud Storage
4. ✅ Connect to Cloud SQL via proxy
5. ✅ Initialize **ALL** configured clinic databases

### What Gets Initialized

The deployment will run:
```bash
python init_db.py --clinic all
```

This initializes:
- All clinics configured in `clinic_config.py`
- Default admin user for each clinic
- Sample doctor user for each clinic
- Sample patients (optional, can be skipped)
- Medical codes (CPT, ICD, DSM)

### Post-Deployment Verification

```bash
# Check Cloud Run deployment
gcloud run services describe pxyc-backend-prod \
  --region=us-central1 \
  --format="value(status.url)"

# Check backend health
curl https://your-backend-url/health

# Check database initialization (requires Cloud SQL Proxy)
# Start proxy
./cloud-sql-proxy --unix-socket=/tmp/cloudsql \
  pxyc-prod:us-central1:pxyc-prod-2 &

# Connect and verify
export DB_PASSWORD=$(gcloud secrets versions access latest --secret="another-quiet-sunday")
psql "host=/tmp/cloudsql/pxyc-prod:us-central1:pxyc-prod-2 \
      dbname=pine_valley_db \
      user=pxyc_app_user" \
  -c "SELECT COUNT(*) FROM users;"
```

## Rollback Plan

If deployment fails:

### 1. Check Logs
```bash
gcloud run services logs read pxyc-backend-prod \
  --region=us-central1 \
  --limit=50
```

### 2. Verify Database Connection
- Check Cloud SQL Proxy started correctly
- Verify database names match configuration
- Check Secret Manager access

### 3. Rollback to Previous Revision
```bash
# List revisions
gcloud run revisions list --service=pxyc-backend-prod \
  --region=us-central1

# Rollback to previous
gcloud run services update-traffic pxyc-backend-prod \
  --region=us-central1 \
  --to-revisions=PREVIOUS_REVISION=100
```

## Common Issues

### Issue 1: "No database configuration found for clinic"
**Cause:** Clinic not configured in `clinic_config.py`  
**Fix:** Add clinic to configuration or use existing clinic names

### Issue 2: Database initialization fails
**Cause:** Database doesn't exist on Cloud SQL  
**Fix:** Create databases manually (see Step 1)

### Issue 3: "Table already exists"
**Cause:** Database already initialized  
**Fix:** This is normal - initialization script skips existing data

### Issue 4: Permission denied on Cloud SQL
**Cause:** Service account lacks permissions  
**Fix:** Grant Cloud SQL Client role to deploy service account

## Production Checklist

Before deploying to production:

- [ ] All clinic databases created on Cloud SQL
- [ ] Secrets exist and are accessible
- [ ] Service account has correct permissions
- [ ] Clinic configuration verified in `clinic_config.py`
- [ ] Backup strategy in place for each database
- [ ] Monitoring/alerting configured
- [ ] CORS origins updated for production domains
- [ ] Environment variables set correctly in Cloud Run

## Phase 2 Status

✅ **Completed:**
- One database per clinic architecture
- Clinic configuration system
- Initialization scripts for multiple clinics
- Local testing passed

⏭️ **Next Steps:**
- Google Cloud Identity Platform (GCIP)
- Logging infrastructure
- Safe-data harbor implementation

## References

- **Full Documentation:** `docs/Phase2_MultiClinic_Database_Setup.md`
- **Quick Reference:** `backend/CLINIC_MANAGEMENT.md`
- **Deployment Script:** `.github/workflows/deploy.yml`
- **Configuration:** `backend/app/clinic_config.py`

