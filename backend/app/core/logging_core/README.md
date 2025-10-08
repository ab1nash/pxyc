# Activity Logger - User Guide

Lightweight GCP Cloud Logging for user activities and security events.

## Quick Start

```python
from app.core.logging_core import Logger, LogAction

# Simple usage
Logger.log(
    action=LogAction.LOGIN_SUCCESS,
    user_id="user_123",
    clinic_id="clinic_abc"
)
```

## Setup

### Production (Cloud Run)
**No setup needed.** Automatically uses GCP credentials.

### Local Development

**Option 1: Use your account (easiest)**
```bash
gcloud auth application-default login
```

**Option 2: Service account**
```bash
# Create & download key
gcloud iam service-accounts create pxyc-logging-dev
gcloud projects add-iam-policy-binding PROJECT_ID \
  --member="serviceAccount:pxyc-logging-dev@PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/logging.logWriter"
gcloud iam service-accounts keys create ~/pxyc-logging-key.json \
  --iam-account=pxyc-logging-dev@PROJECT_ID.iam.gserviceaccount.com

# Set env variable
export GOOGLE_APPLICATION_CREDENTIALS=~/pxyc-logging-key.json
```

**Option 3: No setup (dev mode)**
- Logger auto-falls back to stderr
- Works fine for development
- You'll see: `[LOGGING] GCP Cloud Logging unavailable`

## Usage Examples

### Authentication
```python
Logger.auth_event(
    action=LogAction.LOGIN_SUCCESS,
    username="dr.smith",
    clinic_id="clinic_123",
    ip_address="192.168.1.1",
    success=True
)
```

### Data Access
```python
Logger.data_access(
    action=LogAction.PATIENT_VIEWED,
    user_id="user_123",
    username="dr.smith",
    clinic_id="clinic_abc",
    resource_type="patient",
    resource_id="patient_456",
    ip_address="192.168.1.1"
)
```

### Security Events
```python
Logger.security_event(
    action=LogAction.PRIVILEGE_BREACH_ATTEMPT,
    user_id="user_123",
    username="biller",
    clinic_id="clinic_abc",
    details={"attempted_action": "delete_user", "user_role": "biller"}
)
```

### Safe Harbor
```python
Logger.log(
    action=LogAction.SDH_DATA_ACCESSED,
    user_id="user_123",
    clinic_id="clinic_abc",
    resource_type="session_data",
    resource_id="session_789",
    details={"anonymized": True}
)
```

### Using Decorators (in endpoints)
```python
from app.core.logging_core import log_data_operation, extract_client_ip

@log_data_operation(LogAction.PATIENT_VIEWED, "patient")
async def get_patient(
    request: Request,
    patient_id: str,
    auth_context: AuthContext
):
    # Automatically logs the data access
    return patient_data
```

## Log Actions (enums)

**Authentication:** `LOGIN_SUCCESS`, `LOGIN_FAILED`, `LOGOUT`, `PASSWORD_CHANGED`, `TOKEN_REFRESHED`

**Security:** `PRIVILEGE_BREACH_ATTEMPT`, `UNAUTHORIZED_ACCESS_ATTEMPT`

**User Mgmt:** `USER_CREATED`, `USER_UPDATED`, `USER_DELETED`, `USER_ACTIVATED`, `USER_DEACTIVATED`

**Data Access:** `PATIENT_*`, `SESSION_*`, `CLAIM_*` (VIEWED, CREATED, UPDATED, DELETED)

**Safe Harbor:** `SDH_DATA_ACCESSED`, `SDH_DATA_ANONYMIZED`, `SDH_DATA_EXPORTED`

## Viewing Logs in GCP

```bash
# Recent logs
gcloud logging read "logName=projects/PROJECT_ID/logs/pxyc-activity-log" --limit 10

# Filter by action
gcloud logging read 'jsonPayload.action="login_success"' --limit 10

# Filter by clinic
gcloud logging read 'jsonPayload.clinic_id="clinic_123"' --limit 10
```

## GCP Configuration (One-Time)

### Set 6-year retention (HIPAA compliance):
```bash
gcloud logging buckets create pxyc-activity-logs \
  --location=global \
  --retention-days=2190

gcloud logging sinks create pxyc-activity-sink \
  storage.googleapis.com/pxyc-activity-logs \
  --log-filter='logName="projects/PROJECT_ID/logs/pxyc-activity-log"'
```

### Set budget alert:
```bash
gcloud billing budgets create \
  --billing-account=BILLING_ACCOUNT_ID \
  --display-name="Logging Budget" \
  --budget-amount=50 \
  --threshold-rule=percent=50,percent=90
```

## Error Handling

**The logger never crashes your app.** Triple-layer fail-safe:
1. GCP client init wrapped in try-catch
2. Log writes wrapped in try-catch
3. Main Logger.log() wrapped in try-catch

**Automatic fallback:** GCP → stderr → silent failure

All errors written to stderr (which GCP also captures).

## Cost

See `LOGGING_COST_ANALYSIS.md` for details.

**TL;DR:** $0-10/month for most clinics (GCP free tier covers typical usage).

## Troubleshooting

**"Could not load default credentials"**
- Local dev: Run `gcloud auth application-default login`
- Cloud Run: Check service account has `roles/logging.logWriter`

**No logs in GCP Console**
- Check project ID
- Logs under name: `pxyc-activity-log`
- May take 1-2 min to appear
- Check stderr for fallback messages

**Local dev without GCP**
- It just works! Logs to stderr instead
- No config needed
