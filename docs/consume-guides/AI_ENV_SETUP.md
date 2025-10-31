# AI Services Environment Variables

Add these variables to your `.env` file to enable AI features.

## Google Cloud Project Configuration

```bash
# Required: Your GCP project ID
GCP_PROJECT_ID=pxyc-prod

# Required: GCP region
GCP_LOCATION=us-central1

# Optional: Path to service account JSON (leave empty for default credentials in Cloud Run)
GCP_CREDENTIALS_PATH=

# Required: GCS bucket for training data
VERTEX_AI_STORAGE_BUCKET=pxyc-training-data-lake
```

## AI Feature Configuration

```bash
# Master switch for AI features
VERTEX_AI_ENABLED=true

# Individual feature toggles (all default to true)
AI_SPEECH_TO_TEXT_ENABLED=true
AI_CPT_PREDICTION_ENABLED=true
AI_RULES_ENGINE_ENABLED=true
AI_DENIAL_PREDICTION_ENABLED=true
AI_APPEALS_GENERATION_ENABLED=false
AI_AUTHORIZATION_TRACKING_ENABLED=true
```

## Service-Specific Settings

```bash
# Speech-to-Text
SPEECH_MODEL=medical_dictation
SPEECH_LANGUAGE=en-US

# Model versions for tracking
CPT_MODEL_VERSION=v1.0
DENIAL_MODEL_VERSION=v1.0-minimal

# Usage tracking
TRACK_AI_USAGE=true
```

## Cloud Run Deployment

When deploying to Cloud Run, set these as environment variables in the deployment config.

### Via gcloud CLI:

```bash
gcloud run services update pxyc-backend-prod \
  --region=us-central1 \
  --set-env-vars="GCP_PROJECT_ID=pxyc-prod,GCP_LOCATION=us-central1,VERTEX_AI_ENABLED=true,VERTEX_AI_STORAGE_BUCKET=pxyc-training-data-lake"
```

### Via deploy.yml (GitHub Actions):

These are set in `.github/workflows/deploy.yml` under the Cloud Run deployment step.

