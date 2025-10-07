# GCP Metadata Database Setup

## Overview

The metadata database stores the central user registry and must be deployed to Cloud SQL for production.

**Environment**: Production (GCP)  
**Database Type**: PostgreSQL 14+  
**Estimated Cost**: $7-15/month (db-f1-micro tier)

---

## Option 1: Separate Cloud SQL Instance (Recommended)

### Step 1: Create Cloud SQL Instance

```bash
# Set variables
PROJECT_ID="your-gcp-project-id"
REGION="us-central1"  # Change to your region
INSTANCE_NAME="pxyc-metadata-db"

# Create instance (smallest tier for metadata)
gcloud sql instances create $INSTANCE_NAME \
  --project=$PROJECT_ID \
  --database-version=POSTGRES_14 \
  --tier=db-f1-micro \
  --region=$REGION \
  --root-password="CHANGE_THIS_PASSWORD" \
  --backup \
  --backup-start-time="03:00" \
  --maintenance-window-day=SUN \
  --maintenance-window-hour=4 \
  --enable-bin-log \
  --retained-backups-count=7
```

### Step 2: Create Database and User

```bash
# Create database
gcloud sql databases create pxyc_metadata \
  --instance=$INSTANCE_NAME

# Create user
gcloud sql users create metadata_user \
  --instance=$INSTANCE_NAME \
  --password="CHANGE_THIS_PASSWORD"

# Grant permissions
gcloud sql connect $INSTANCE_NAME --user=postgres
```

In PostgreSQL prompt:
```sql
GRANT ALL PRIVILEGES ON DATABASE pxyc_metadata TO metadata_user;
\c pxyc_metadata
GRANT ALL ON SCHEMA public TO metadata_user;
\q
```

### Step 3: Configure Backend

Add to your backend `.env`:

```bash
# Metadata Database (User Registry)
METADATA_DB_URL=postgresql+psycopg2://metadata_user:PASSWORD@/pxyc_metadata?host=/cloudsql/PROJECT_ID:REGION:pxyc-metadata-db

# Or for external connection (testing):
# METADATA_DB_URL=postgresql+psycopg2://metadata_user:PASSWORD@EXTERNAL_IP/pxyc_metadata
```

### Step 4: Update Cloud Run Service

If using Cloud Run, add connection to service:

```bash
gcloud run services update pxyc-backend \
  --add-cloudsql-instances=$PROJECT_ID:$REGION:pxyc-metadata-db \
  --region=$REGION
```

Or in `cloudrun.yaml`:
```yaml
metadata:
  annotations:
    run.googleapis.com/cloudsql-instances: >
      PROJECT_ID:REGION:pxyc-main-db,
      PROJECT_ID:REGION:pxyc-metadata-db
```

---

## Option 2: Same Instance, Different Database

### Step 1: Create Database in Existing Instance

```bash
INSTANCE_NAME="pxyc-main-db"  # Your existing instance

# Create metadata database
gcloud sql databases create pxyc_metadata \
  --instance=$INSTANCE_NAME
```

### Step 2: Grant Permissions to Existing User

```bash
# Connect to instance
gcloud sql connect $INSTANCE_NAME --user=postgres
```

In PostgreSQL prompt:
```sql
GRANT ALL PRIVILEGES ON DATABASE pxyc_metadata TO pxyc_app_user;
\c pxyc_metadata
GRANT ALL ON SCHEMA public TO pxyc_app_user;
\q
```

### Step 3: Configure Backend

```bash
# Metadata Database (same instance, different database)
METADATA_DB_URL=postgresql+psycopg2://pxyc_app_user:PASSWORD@/pxyc_metadata?host=/cloudsql/PROJECT_ID:REGION:pxyc-main-db
```

---

## Initialize Metadata Database

After setup, initialize the metadata DB:

```bash
# SSH into Cloud Run instance or use Cloud Shell
# Set environment variables first
export METADATA_DB_URL="postgresql+psycopg2://..."
export JWT_SECRET_KEY="your-secret-key"

# Initialize
python init_auth_system.py --all
```

Or include in your deployment script:
```bash
# In your CI/CD pipeline
gcloud run jobs execute init-auth-system \
  --region=$REGION
```

---

## Security Configuration

### 1. Enable SSL/TLS

```bash
# Download server certificate
gcloud sql ssl-certs create client-cert client-key \
  --instance=$INSTANCE_NAME

# Update connection string
METADATA_DB_URL=postgresql+psycopg2://metadata_user:PASSWORD@/pxyc_metadata?host=/cloudsql/PROJECT_ID:REGION:pxyc-metadata-db&sslmode=require
```

### 2. Set Connection Limits

```bash
# Limit connections (metadata DB needs fewer)
gcloud sql instances patch $INSTANCE_NAME \
  --database-flags max_connections=50
```

### 3. Enable Audit Logging

```bash
# Enable Cloud SQL audit logs
gcloud sql instances patch $INSTANCE_NAME \
  --database-flags cloudsql.enable_pgaudit=on
```

---

## Backup Strategy

### Automated Backups (Already Configured)
- Daily backups at 3 AM
- 7-day retention
- Point-in-time recovery enabled

### Manual Backup Before Migration

```bash
# Export metadata before major changes
gcloud sql export sql $INSTANCE_NAME \
  gs://your-backup-bucket/metadata-backup-$(date +%Y%m%d).sql \
  --database=pxyc_metadata
```

### Restore from Backup

```bash
# If needed
gcloud sql import sql $INSTANCE_NAME \
  gs://your-backup-bucket/metadata-backup-YYYYMMDD.sql \
  --database=pxyc_metadata
```

---

## Monitoring

### Set Up Alerts

```bash
# Alert on high connection count
gcloud alpha monitoring policies create \
  --notification-channels=CHANNEL_ID \
  --display-name="Metadata DB High Connections" \
  --condition-display-name="Connections > 40" \
  --condition-threshold-value=40 \
  --condition-threshold-duration=300s
```

### Key Metrics to Monitor

- **Connection count**: Should be < 20 normally
- **CPU utilization**: Should be < 50%
- **Disk usage**: Grow slowly (metadata is small)
- **Query latency**: Should be < 50ms for registry lookups
- **Failed connections**: Should be 0

---

## Cost Optimization

### Recommended Tier: db-f1-micro

Specifications:
- **vCPUs**: 1 shared
- **RAM**: 0.6 GB
- **Storage**: 10 GB (more than enough)
- **Cost**: ~$7.50/month

The metadata database is very lightweight:
- Few tables (just user_registry)
- Small data size (<1 MB even with 10,000 users)
- Low query volume (only during login)

### Auto-scaling (If Needed)

```bash
# Enable auto-scaling for storage only
gcloud sql instances patch $INSTANCE_NAME \
  --storage-auto-increase \
  --storage-auto-increase-limit=20
```

---

## Migration from SQLite to Cloud SQL

### Step 1: Export from SQLite

```bash
# On local machine with existing SQLite DB
sqlite3 pxyc_metadata.db .dump > metadata_dump.sql
```

### Step 2: Convert to PostgreSQL

```bash
# Install converter
pip install pgloader

# Or manually edit dump file:
# - Change AUTOINCREMENT to SERIAL
# - Change TEXT to VARCHAR where appropriate
# - Fix timestamp formats
```

### Step 3: Import to Cloud SQL

```bash
# Upload dump to Cloud Storage
gsutil cp metadata_dump.sql gs://your-bucket/

# Import to Cloud SQL
gcloud sql import sql $INSTANCE_NAME \
  gs://your-bucket/metadata_dump.sql \
  --database=pxyc_metadata
```

---

## Testing Connection

### From Local Machine

```bash
# Get external IP
gcloud sql instances describe $INSTANCE_NAME \
  --format="get(ipAddresses[0].ipAddress)"

# Test connection (add your IP to authorized networks first)
gcloud sql instances patch $INSTANCE_NAME \
  --authorized-networks=YOUR_IP/32

# Test with psql
psql "postgresql://metadata_user:PASSWORD@EXTERNAL_IP/pxyc_metadata"
```

### From Cloud Run

Test in a deployed container:
```python
# test_metadata_connection.py
from app.metadata_db import get_metadata_session

try:
    db = get_metadata_session()
    result = db.execute("SELECT 1")
    print("✅ Metadata DB connection successful!")
    db.close()
except Exception as e:
    print(f"❌ Connection failed: {e}")
```

---

## Troubleshooting

### "No such instance"
- Check instance name and region
- Verify project ID

### "Connection refused"
- Check Cloud Run has `--add-cloudsql-instances` configured
- Verify `/cloudsql` socket directory exists
- Check service account has `cloudsql.client` role

### "Authentication failed"
- Verify username and password
- Check user has permissions on database
- Try connecting with root user first

### "Too many connections"
- Check for connection leaks in code
- Increase max_connections flag
- Use connection pooling

---

## Production Checklist

- [ ] Cloud SQL instance created
- [ ] Database and user configured
- [ ] SSL/TLS enabled
- [ ] Automated backups configured
- [ ] Monitoring alerts set up
- [ ] Connection tested from Cloud Run
- [ ] Migration from SQLite completed
- [ ] User registry verified (run `init_auth_system.py`)
- [ ] First admin login tested
- [ ] Environment variables updated in Secret Manager
- [ ] Documentation updated with connection details

---

## Security Best Practices

1. **Never use root password in production**
2. **Store credentials in Secret Manager**, not .env files
3. **Enable VPC peering** for private IP connection
4. **Rotate passwords** every 90 days
5. **Monitor failed login attempts** in audit logs
6. **Regular backups** before any schema changes
7. **Test restore procedures** monthly

---

## Environment Variables Reference

### Development (SQLite)
```bash
METADATA_DB_URL=sqlite:///pxyc_metadata.db
```

### Production (Cloud SQL - Unix Socket)
```bash
METADATA_DB_URL=postgresql+psycopg2://metadata_user:PASSWORD@/pxyc_metadata?host=/cloudsql/PROJECT:REGION:INSTANCE
```

### Production (Cloud SQL - Private IP)
```bash
METADATA_DB_URL=postgresql+psycopg2://metadata_user:PASSWORD@PRIVATE_IP/pxyc_metadata?sslmode=require
```

### Production (Cloud SQL - Public IP with SSL)
```bash
METADATA_DB_URL=postgresql+psycopg2://metadata_user:PASSWORD@PUBLIC_IP/pxyc_metadata?sslmode=verify-ca&sslcert=client-cert.pem&sslkey=client-key.pem&sslrootcert=server-ca.pem
```

---

## Next Steps

After metadata DB is set up:

1. **Update deployment configuration** with new connection string
2. **Run migration** to sync users to registry
3. **Test authentication flow** end-to-end
4. **Set up monitoring** dashboard
5. **Document for team** (connection details, backup procedures)
6. **Plan Phase 2**: Firebase integration

---

**Questions?** See main auth documentation: `docs/AUTHENTICATION_SYSTEM.md`

