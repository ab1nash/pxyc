# Vertex AI Setup Guide

**Purpose:** Step-by-step guide to configure Google Cloud Vertex AI for the Pxyc RCM platform.

**Audience:** System administrators, DevOps engineers setting up new environments.

**Time Required:** ~15 minutes

---

## Prerequisites

- GCP Project created (we use `pxyc-prod`)
- `gcloud` CLI installed and authenticated
- `gsutil` CLI available
- Owner or Editor permissions on the GCP project

---

## Step 1: Enable Required APIs

Enable all necessary Google Cloud APIs:

```bash
gcloud services enable \
  aiplatform.googleapis.com \
  speech.googleapis.com \
  language.googleapis.com \
  storage.googleapis.com \
  secretmanager.googleapis.com \
  --project=pxyc-prod
```

**Verification:**
Visit https://console.cloud.google.com/apis/dashboard?project=pxyc-prod
- All 5 APIs should show as "Enabled"

---

## Step 2: Create AI Service Account

Create a dedicated service account for AI operations:

```bash
# Create service account
gcloud iam service-accounts create pxyc-ai-service \
    --display-name="Pxyc AI Service Account" \
    --project=pxyc-prod
```

**Verification:**
```bash
gcloud iam service-accounts list --project=pxyc-prod | grep pxyc-ai-service
```
Should show: `pxyc-ai-service@pxyc-prod.iam.gserviceaccount.com`

---

## Step 3: Grant Permissions

Grant necessary IAM roles to the service account:

```bash
# Vertex AI permissions
gcloud projects add-iam-policy-binding pxyc-prod \
    --member="serviceAccount:pxyc-ai-service@pxyc-prod.iam.gserviceaccount.com" \
    --role="roles/aiplatform.user"

# Storage permissions (for training data)
gcloud projects add-iam-policy-binding pxyc-prod \
    --member="serviceAccount:pxyc-ai-service@pxyc-prod.iam.gserviceaccount.com" \
    --role="roles/storage.admin"

# Speech-to-Text permissions
gcloud projects add-iam-policy-binding pxyc-prod \
    --member="serviceAccount:pxyc-ai-service@pxyc-prod.iam.gserviceaccount.com" \
    --role="roles/speech.client"

# Natural Language permissions
gcloud projects add-iam-policy-binding pxyc-prod \
    --member="serviceAccount:pxyc-ai-service@pxyc-prod.iam.gserviceaccount.com" \
    --role="roles/language.admin"
```

**Verification:**
```bash
gcloud projects get-iam-policy pxyc-prod \
  --flatten="bindings[].members" \
  --filter="bindings.members:pxyc-ai-service@pxyc-prod.iam.gserviceaccount.com"
```
Should list all 4 roles.

---

## Step 4: Create Training Data Bucket

Create a GCS bucket for de-identified training data:

```bash
# Create bucket
gsutil mb -p pxyc-prod -l us-central1 gs://pxyc-training-data-lake/

# Enable uniform bucket-level access
gsutil uniformbucketlevelaccess set on gs://pxyc-training-data-lake/

# Grant service account access
gsutil iam ch serviceAccount:pxyc-ai-service@pxyc-prod.iam.gserviceaccount.com:objectAdmin \
    gs://pxyc-training-data-lake/
```

**Verification:**
Visit https://console.cloud.google.com/storage/browser?project=pxyc-prod
- Bucket `pxyc-training-data-lake` should exist
- Location: us-central1

Or via CLI:
```bash
gsutil ls -L gs://pxyc-training-data-lake/ | head -10
```

---

## Step 5: Create Service Account Key (Local Development Only)

**⚠️ Note:** Skip this for production Cloud Run deployment (uses Workload Identity).

```bash
# Create and download key
gcloud iam service-accounts keys create ~/pxyc-ai-key.json \
    --iam-account=pxyc-ai-service@pxyc-prod.iam.gserviceaccount.com \
    --project=pxyc-prod

# Move to secure location
mkdir -p ~/.gcp
mv ~/pxyc-ai-key.json ~/.gcp/pxyc-ai-key.json
chmod 600 ~/.gcp/pxyc-ai-key.json
```

**Verification:**
```bash
ls -la ~/.gcp/pxyc-ai-key.json
```
Should show file with 600 permissions.

---

## Step 6: Configure Application

Add these variables to your `backend/.env` file:

```env
# Vertex AI Configuration
GCP_PROJECT_ID=pxyc-prod
GCP_REGION=us-central1
VERTEX_AI_LOCATION=us-central1
TRAINING_DATA_BUCKET=pxyc-training-data-lake

# Local development only
GOOGLE_APPLICATION_CREDENTIALS=/home/your-user/.gcp/pxyc-ai-key.json
```

---

## Step 7: Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

---

## Step 8: Verify Setup

Run the verification script:

```bash
cd backend
python3 test_vertex_setup.py
```

**Expected output:**
```
============================================================
  VERTEX AI SETUP VERIFICATION
============================================================

✓ GCP_PROJECT_ID: pxyc-prod
✓ GCP_REGION: us-central1
✓ Vertex AI API accessible
✓ Bucket 'pxyc-training-data-lake' found and accessible
✓ Speech-to-Text API accessible
✓ Safe Harbor configuration loaded

============================================================
  SETUP VERIFICATION COMPLETE
============================================================

✓ Core infrastructure is ready!
```

---

## GCP Console Verification (Visual)

### 1. APIs Dashboard
https://console.cloud.google.com/apis/dashboard?project=pxyc-prod

All required APIs should show as "Enabled".

### 2. Service Accounts
https://console.cloud.google.com/iam-admin/serviceaccounts?project=pxyc-prod

`pxyc-ai-service` should be listed and "Active".

### 3. Storage Browser
https://console.cloud.google.com/storage/browser?project=pxyc-prod

`pxyc-training-data-lake` bucket should exist in us-central1.

### 4. Vertex AI Console
https://console.cloud.google.com/vertex-ai?project=pxyc-prod

Should load without errors (will be empty initially).

---

## Cloud Run Deployment (Production)

For Cloud Run, use **Workload Identity** instead of key files:

```bash
# Get Cloud Run service account
CLOUD_RUN_SA=$(gcloud run services describe pxyc-backend \
  --region=us-central1 \
  --format='value(spec.template.spec.serviceAccountName)')

# Grant same permissions to Cloud Run SA
gcloud projects add-iam-policy-binding pxyc-prod \
    --member="serviceAccount:${CLOUD_RUN_SA}" \
    --role="roles/aiplatform.user"

gcloud projects add-iam-policy-binding pxyc-prod \
    --member="serviceAccount:${CLOUD_RUN_SA}" \
    --role="roles/storage.admin"

gcloud projects add-iam-policy-binding pxyc-prod \
    --member="serviceAccount:${CLOUD_RUN_SA}" \
    --role="roles/speech.client"
```

**Important:** Remove `GOOGLE_APPLICATION_CREDENTIALS` from Cloud Run environment variables - Workload Identity handles authentication automatically.

---

## Troubleshooting

### "API has not been used" Error
```bash
# Enable the specific API
gcloud services enable aiplatform.googleapis.com --project=pxyc-prod
```

### "403 Permission Denied" Error
```bash
# Verify service account has correct roles
gcloud projects get-iam-policy pxyc-prod \
  --flatten="bindings[].members" \
  --filter="bindings.members:pxyc-ai-service"
```

### "Bucket not found" Error
```bash
# List all buckets
gsutil ls -p pxyc-prod

# Create if missing
gsutil mb -p pxyc-prod -l us-central1 gs://pxyc-training-data-lake/
```

### "Invalid credentials" Error
```bash
# Verify key file exists and is valid
ls -la ~/.gcp/pxyc-ai-key.json

# Test authentication
gcloud auth activate-service-account \
  --key-file=~/.gcp/pxyc-ai-key.json
```

### "Cannot import name 'tarfile'" Error
```bash
# Install compatibility package
pip install backports.tarfile==1.0.0
pip install --upgrade google-cloud-aiplatform
```

---

## Next Steps

After successful setup:

1. **Test via API:** Start the backend and test:
   ```
   GET /api/v1/vertex-test/health
   ```

2. **Deploy AI models:** When ready, deploy CPT coding and denial prediction models to Vertex AI endpoints.

3. **Update configuration:** Add model endpoint IDs to `.env`:
   ```
   SESSION_CODING_ENDPOINT=projects/pxyc-prod/locations/us-central1/endpoints/ENDPOINT_ID
   ```

4. **Begin Phase 2:** Implement Speech-to-Text and Documentation Engine.

---

## Cost Considerations

**Initial Setup:** Free (no charges)

**Ongoing Costs:**
- **Storage:** ~$0.02/GB/month for training data
- **Vertex AI API calls:** Pay per request (pricing varies by model)
- **Speech-to-Text:** ~$0.006 per 15 seconds of audio
- **Language API:** ~$1-2 per 1000 requests

**Recommendation:** Set up billing alerts in GCP Console.

---

## Security Best Practices

1. ✅ **Never commit service account keys** to version control
2. ✅ **Use Workload Identity** for Cloud Run (not key files)
3. ✅ **Rotate service account keys** every 90 days (local dev only)
4. ✅ **Use least-privilege** - only grant necessary roles
5. ✅ **Enable audit logging** for AI API calls
6. ✅ **Restrict bucket access** - only AI service account needs access

---

## Support

For issues or questions:
- Check troubleshooting section above
- Review `docs/VERTEX_AI_IMPLEMENTATION.md` for technical details
- Run verification script: `python3 test_vertex_setup.py`

