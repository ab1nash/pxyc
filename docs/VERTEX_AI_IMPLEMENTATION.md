# Vertex AI Implementation & Technical Reference

**Last Updated:** October 31, 2025  
**Status:** Phase 0 Complete - Infrastructure Ready

---

## Architecture Overview

### Design Principles

1. **HIPAA Compliance First:** All PHI passes through Safe Harbor de-identification before AI processing
2. **Modular Services:** Each AI capability is an independent service
3. **Fail-Safe Operations:** AI failures never crash the application
4. **Audit Everything:** All AI operations logged for compliance
5. **Human-in-the-Loop:** AI provides suggestions, humans make final decisions

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                     Pxyc RCM Platform                        │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐        ┌─────────────────┐               │
│  │   Clinical   │──PHI──>│  Safe Harbor    │               │
│  │     Data     │        │  De-identify    │               │
│  └──────────────┘        └────────┬────────┘               │
│                                    │                         │
│                            De-identified Data                │
│                                    │                         │
│                                    ▼                         │
│               ┌────────────────────────────────┐            │
│               │   Vertex AI Services Layer     │            │
│               ├────────────────────────────────┤            │
│               │  • Session Coding              │            │
│               │  • Rules Engine (RAG)          │            │
│               │  • Denial Prediction           │            │
│               │  • Appeals Generation          │            │
│               └────────────────────────────────┘            │
│                                    │                         │
│                              AI Suggestions                  │
│                                    │                         │
│                                    ▼                         │
│               ┌────────────────────────────────┐            │
│               │   Human Review & Approval      │            │
│               └────────────────────────────────┘            │
└─────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │   GCP Vertex AI         │
                    ├─────────────────────────┤
                    │  • Prediction Endpoints │
                    │  • Vertex AI Search     │
                    │  • Speech-to-Text       │
                    │  • Natural Language API │
                    └─────────────────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │   Training Data Lake    │
                    │   (GCS - De-identified) │
                    └─────────────────────────┘
```

---

## Code Structure

### Directory Organization

```
backend/app/
├── core/
│   ├── ai_core/                    # AI Infrastructure
│   │   ├── vertex_config.py        # Configuration management
│   │   ├── vertex_client.py        # Base client with auth & error handling
│   │   ├── ai_platform.py          # Legacy Gemini integration
│   │   └── data_anonymizer.py      # Wraps Safe Harbor for AI use
│   │
│   └── data_impl/
│       └── safe_harbor/
│           └── etl_pipeline.py     # Extract-Transform-Load for training data
│
├── services/
│   └── ai/                         # AI Service Implementations
│       ├── vertex_test_service.py  # Setup verification
│       └── (future: session_coding_service.py, etc.)
│
└── api/
    └── vertex_test.py              # Test endpoints for verification
```

### Key Files

#### `vertex_config.py`
- Centralized configuration from environment variables
- Singleton pattern for global config access
- Validation of required settings

#### `vertex_client.py`
- Base class for all Vertex AI services
- Handles GCP authentication
- Standardized error handling and mapping
- Audit logging for all AI operations

#### `etl_pipeline.py`
- Extracts session data from clinic databases
- De-identifies via Safe Harbor (18 HIPAA identifiers)
- Loads to GCS in JSONL format for training

---

## Configuration

### Environment Variables

```env
# Required
GCP_PROJECT_ID=pxyc-prod
GCP_REGION=us-central1
VERTEX_AI_LOCATION=us-central1
TRAINING_DATA_BUCKET=pxyc-training-data-lake

# Local development only
GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json

# Populated after model deployment
SESSION_CODING_ENDPOINT=projects/pxyc-prod/locations/us-central1/endpoints/XXX
DENIAL_PREDICTION_ENDPOINT=projects/pxyc-prod/locations/us-central1/endpoints/YYY
VERTEX_SEARCH_DATASTORE_ID=datastore-id
```

### Configuration Loading

```python
from app.core.ai_core.vertex_config import get_vertex_config

config = get_vertex_config()  # Singleton instance
# Access via config.project_id, config.location, etc.
```

---

## Safe Harbor Integration

### Data Flow for AI Training

```
Clinic DB → Extract Sessions → Safe Harbor De-identify → GCS Bucket
                                      ↓
                         Removes 18 HIPAA Identifiers:
                         • Names, addresses, dates
                         • Phone, email, SSN
                         • Medical record numbers
                         • etc.
```

### ETL Pipeline Usage

```python
from app.core.data_impl.safe_harbor.etl_pipeline import SafeHarborETL

etl = SafeHarborETL()

# Process sessions from a clinic
sessions = get_sessions_from_db(clinic_id="clinic_123")

result = etl.run_etl_pipeline(
    sessions=sessions,
    clinic_id="clinic_123",
    dataset_name="session_coding"  # Target dataset
)

# Result includes:
# - batch_id: Unique identifier
# - gcs_path: Location in bucket
# - stats: Deidentification statistics
```

### GCS Bucket Structure

```
gs://pxyc-training-data-lake/
├── session_coding/
│   ├── 2025/
│   │   ├── 10/
│   │   │   ├── batch_20251031_120000.jsonl
│   │   │   └── batch_20251031_140000.jsonl
│   │   └── 11/
│   └── ...
├── denial_prediction/
└── rules_engine/
```

### JSONL Format Example

```json
{"session_id_hash":"a1b2c3d4","duration_minutes":55,"cpt_code":"90837","assessment_deidentified":"Patient [NAME_1] reports anxiety..."}
{"session_id_hash":"e5f6g7h8","duration_minutes":45,"cpt_code":"90834","assessment_deidentified":"[NAME_2] presents with depression..."}
```

---

## Error Handling

### Standardized Error Responses

All AI services return consistent error structures:

```python
{
    "success": False,
    "error": "Permission denied",
    "message": "Insufficient permissions to access Vertex AI",
    "details": {
        "operation": "predict",
        "error_type": "PermissionDenied",
        "error_message": "..."
    }
}
```

### Error Mapping

| GCP Exception | User Message | HTTP Status |
|--------------|--------------|-------------|
| `NotFound` | Resource not found | 404 |
| `PermissionDenied` | Insufficient permissions | 403 |
| `ResourceExhausted` | Quota exceeded | 429 |
| `DeadlineExceeded` | Request timeout | 504 |
| `Other` | AI service error | 500 |

### Fail-Safe Design

```python
try:
    result = ai_service.predict(data)
except Exception as e:
    # Log error but don't crash
    Logger.log(action=LogAction.AI_ERROR, details={"error": str(e)})
    
    # Return fallback result
    return {"success": False, "fallback": True}
```

**Critical:** AI failures NEVER crash the main application. Always provide graceful degradation.

---

## Logging & Audit Trail

### AI Operation Logging

Every AI request/response is logged:

```python
# Request log
Logger.log(
    action=LogAction.AI_REQUEST,
    user_id=user_id,
    clinic_id=clinic_id,
    details={
        "service": "session_coding",
        "operation": "predict_cpt_code",
        "session_id": session_id
    }
)

# Response log
Logger.log(
    action=LogAction.AI_RESPONSE,
    user_id=user_id,
    clinic_id=clinic_id,
    details={
        "service": "session_coding",
        "operation": "predict_cpt_code",
        "success": True,
        "prediction": "90837",
        "confidence": 0.95
    }
)
```

### Log Actions Available

- `AI_REQUEST` - AI service called
- `AI_RESPONSE` - AI service responded
- `AI_ERROR` - AI operation failed
- `AI_MODEL_PREDICTION` - Model made a prediction
- `AI_SUGGESTION_ACCEPTED` - User accepted AI suggestion
- `AI_SUGGESTION_REJECTED` - User rejected/overrode AI suggestion

### GCP Cloud Logging Integration

All logs automatically flow to GCP Cloud Logging:
- Queryable via GCP Console
- Exportable to BigQuery for analysis
- Retention: 30 days default (configurable)

---

## Testing Infrastructure

### Test Endpoints

```bash
# Health check (tests all components)
GET /api/v1/vertex-test/health

# Individual tests
GET /api/v1/vertex-test/connection    # Vertex AI API
GET /api/v1/vertex-test/storage       # GCS bucket
GET /api/v1/vertex-test/config        # Configuration status
```

### Verification Script

```bash
python3 test_vertex_setup.py
```

Tests:
1. Environment variable configuration
2. GCS bucket access
3. Vertex AI API connectivity
4. Speech-to-Text API access
5. Safe Harbor de-identification

### Unit Testing AI Services

```python
from app.services.ai.vertex_test_service import VertexAITestService

def test_vertex_connection():
    service = VertexAITestService()
    result = service.test_connection()
    
    assert result["success"] == True
    assert result["project_id"] == "pxyc-prod"
```

---

## Extending the Platform

### Adding a New AI Service

1. **Create service class** (inherit from `VertexAIClient`):

```python
# backend/app/services/ai/my_new_service.py
from app.core.ai_core.vertex_client import VertexAIClient

class MyNewService(VertexAIClient):
    def __init__(self):
        super().__init__()  # Handles auth, config
    
    def my_ai_operation(self, data):
        try:
            self._log_ai_request("my_service", "my_operation")
            
            # Your AI logic here
            result = self._call_vertex_api(data)
            
            self._log_ai_response("my_service", "my_operation", True)
            return result
            
        except Exception as e:
            return self._handle_vertex_error(e, "my_operation")
```

2. **Create API endpoint**:

```python
# backend/app/api/my_new_endpoint.py
from fastapi import APIRouter, Depends
from app.services.ai.my_new_service import MyNewService

router = APIRouter(prefix="/api/v1/my-service")

@router.post("/predict")
async def predict(data: dict, current_user: dict = Depends(get_current_user)):
    service = MyNewService()
    return service.my_ai_operation(data)
```

3. **Register router** in `app/api/routers.py`

4. **Add tests**

### Adding Model Endpoints

After deploying models to Vertex AI:

1. Get endpoint ID from GCP Console
2. Add to `.env`:
   ```
   MY_MODEL_ENDPOINT=projects/pxyc-prod/locations/us-central1/endpoints/ENDPOINT_ID
   ```
3. Add to `vertex_config.py`:
   ```python
   my_model_endpoint: Optional[str] = None
   ```
4. Load in service:
   ```python
   endpoint = self.config.my_model_endpoint
   ```

---

## Common Issues & Solutions

### Issue: "Cannot import google.cloud packages"

**Cause:** Namespace package conflict

**Solution:**
```bash
pip uninstall -y google-cloud-* backports.*
pip install google-cloud-core==2.4.1
pip install -r requirements.txt
```

### Issue: "403 Permission Denied" on GCS

**Cause:** Service account lacks bucket permissions

**Solution:**
```bash
gsutil iam ch serviceAccount:pxyc-ai-service@pxyc-prod.iam.gserviceaccount.com:objectAdmin \
    gs://pxyc-training-data-lake/
```

### Issue: "API not enabled"

**Cause:** Vertex AI API not enabled in project

**Solution:**
```bash
gcloud services enable aiplatform.googleapis.com --project=pxyc-prod
```

### Issue: "Invalid credentials"

**Cause:** Service account key file missing or invalid

**Solution:**
```bash
# Verify file exists
ls -la ~/.gcp/pxyc-ai-key.json

# Re-create if needed
gcloud iam service-accounts keys create ~/.gcp/pxyc-ai-key.json \
    --iam-account=pxyc-ai-service@pxyc-prod.iam.gserviceaccount.com
```

### Issue: "backports.tarfile" import error

**Cause:** Python 3.10+ compatibility issue

**Solution:**
```bash
pip install backports.tarfile==1.0.0
```

---

## Performance Considerations

### API Latency Targets

| Operation | Target | Notes |
|-----------|--------|-------|
| CPT Code Prediction | <2s | Real-time inference |
| Rules Engine Query | <1.5s | RAG with caching |
| Denial Prediction | <1s | Lightweight model |
| Speech-to-Text | ~1x audio | Streaming recommended |

### Optimization Strategies

1. **Caching:** Cache frequent rules engine queries
2. **Batch Processing:** Process multiple sessions in ETL batches
3. **Async Operations:** Use async for non-blocking AI calls
4. **Model Selection:** Choose appropriate model sizes for latency requirements

### Cost Optimization

1. **Use batch predictions** when real-time not needed
2. **Cache common queries** (rules engine)
3. **Set prediction timeouts** to avoid long-running requests
4. **Monitor quota usage** via GCP Console

---

## Security Considerations

### PHI Protection

✅ **NEVER pass PHI to AI services**
- All data goes through Safe Harbor first
- ETL pipeline automatically de-identifies
- Audit logs track all AI data access

### Authentication

- **Local dev:** Service account key (rotate every 90 days)
- **Cloud Run:** Workload Identity (no keys needed)
- **API calls:** JWT authentication required

### Audit Compliance

- All AI operations logged
- 6-year log retention (HIPAA requirement)
- Exportable to BigQuery for compliance reporting

---

## Future Phases

### Phase 2: Documentation Engine (Weeks 2-3)
- Speech-to-Text integration
- Structured questionnaires (PHQ-9, GAD-7)
- Composite clinical note generation

### Phase 3: Session Coding AI (Weeks 4-5)
- CPT code prediction model
- NLP entity extraction
- Integration with medical coding orchestrator

### Phase 4: Geo-Aware Rules Engine (Weeks 6-7)
- Vertex AI Search knowledge base
- RAG-based rule retrieval
- Automated policy scraping

### Phase 5: Denial Management (Weeks 8-10)
- Predictive denial analytics
- Automated appeal letter generation
- Feedback loop for model improvement

---

## References

- [Vertex AI Documentation](https://cloud.google.com/vertex-ai/docs)
- [Safe Harbor Implementation](./HIPAA/SAFE_HARBOR_IMPL.md)
- [AI Tech Spec](../ignore-docs/Pxyc_AI-Tech%20Spec.md)
- [Setup Guide](./consume-guides/VERTEX_AI_SETUP_GUIDE.md)

---

## Change Log

| Date | Phase | Changes |
|------|-------|---------|
| 2025-10-31 | Phase 0 | Infrastructure setup complete |
| TBD | Phase 2 | Documentation Engine |
| TBD | Phase 3 | Session Coding AI |

