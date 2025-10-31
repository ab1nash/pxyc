# Troubleshooting: Enhanced Clinical Documentation

## Symptom: Documentation Lost on Page Refresh or Tab Change

**What you'll see:**
- Fill out the enhanced documentation dialog (MSE, Risk Assessment, Interventions, etc.)
- Save successfully
- Refresh page or navigate away and come back
- All the enhanced fields are empty/lost
- Basic fields (assessment, diagnosis) might be fine, but MSE, risk assessment, interventions are gone

## Quick Fix Checklist

### 1. Restart Backend Server
```bash
cd backend
# Stop current server (Ctrl+C)
python main.py
```
**Why:** Backend API changes require restart to load updated endpoints.

### 2. Check Backend API Model
File: `backend/app/api/clinical_documentation.py`

Verify `ClinicalDocumentationRequest` has enhanced fields:
```python
class ClinicalDocumentationRequest(BaseModel):
    assessment: Optional[str] = None
    diagnosis: Optional[str] = None
    # ... other standard fields ...
    
    # Enhanced documentation fields (AI Phase 2)
    audio_transcript: Optional[str] = None
    mental_status_exam: Optional[dict] = None
    risk_assessment: Optional[dict] = None
    subjective_report: Optional[str] = None
    interventions_used: Optional[List[str]] = None
    content_of_therapy: Optional[str] = None
    progress_toward_goals: Optional[str] = None
    clinical_summary: Optional[str] = None
```

### 3. Check Response Model
Same file, verify `ClinicalDocumentationResponse` also has these fields:
```python
class ClinicalDocumentationResponse(BaseModel):
    # ... standard fields ...
    
    # Enhanced documentation fields (returned when present)
    audio_transcript: Optional[str] = None
    mental_status_exam: Optional[dict] = None
    # ... etc
```

### 4. Verify GET Endpoint Unpacks Data
In the GET endpoint (`get_clinical_documentation`), check for this logic:
```python
# Try to unpack composite note if it exists
composite_note_data = {}
if session.notes:
    try:
        parsed_notes = json.loads(session.notes)
        if isinstance(parsed_notes, dict) and "composite_note" in parsed_notes:
            composite = parsed_notes.get("composite_note", {})
            composite_note_data = {
                "audio_transcript": composite.get("audio_transcript"),
                "mental_status_exam": composite.get("mental_status_exam"),
                # ... etc
            }
```

## Testing

### Manual Test Flow

1. **Save Test:**
   ```bash
   # Open browser console
   # Fill out documentation
   # Click Save
   # Check Network tab for PUT request
   # Verify request payload includes enhanced fields
   ```

2. **Retrieve Test:**
   ```bash
   # Refresh page
   # Click on same session
   # Check Network tab for GET request
   # Verify response includes enhanced fields at top level
   ```

3. **Database Check:**
   ```bash
   cd backend
   sqlite3 pxyc.db
   
   SELECT notes FROM sessions WHERE id='<session_id>' LIMIT 1;
   # Should see JSON with "composite_note" structure
   ```

### Quick Python Test
```bash
cd backend
python -c "
import json

# Test save logic
data = {
    'mental_status_exam': {'mood': 'stable'},
    'risk_assessment': {'si_overall_risk': 'Low'},
    'interventions_used': ['CBT', 'Relaxation']
}

# Simulate save
saved = json.dumps({
    'composite_note': data,
    'legacy_notes': 'Plain notes'
})
print('Saved:', saved[:80])

# Simulate retrieve
loaded = json.loads(saved)
print('Retrieved MSE:', loaded['composite_note']['mental_status_exam'])
print('✅ Test passed!' if loaded['composite_note']['mental_status_exam'] else '❌ Test failed!')
"
```

## Common Issues

### Issue 1: Fields Save But Don't Load

**Symptom:** Data in database but doesn't appear in dialog.

**Check:**
- Frontend `useEffect` in `EnhancedClinicalDocumentationDialog.jsx`
- Should load enhanced fields from `selectedSession`:

```javascript
useEffect(() => {
  if (selectedSession) {
    setAudioTranscript(selectedSession.audio_transcript || '');
    setMseData(selectedSession.mental_status_exam || {});
    setRiskData(selectedSession.risk_assessment || {});
    // ... etc
  }
}, [selectedSession?.id]);
```

### Issue 2: 422 Validation Error on Save

**Symptom:** Backend returns 422 error when saving.

**Solution:** Check that request model fields are `Optional[...]`, not required:
```python
assessment: Optional[str] = None  # ✅ Correct
assessment: str  # ❌ Wrong - makes it required
```

### Issue 3: Notes Field Shows Raw JSON

**Symptom:** Plain notes section shows something like `{"composite_note":{...}}`

**Solution:** GET endpoint should use `notes_display` instead of raw `session.notes`:
```python
# Extract legacy notes
notes_display = parsed_notes.get("legacy_notes", "")

# Return it
return ClinicalDocumentationResponse(
    notes=notes_display or "",  # ✅ Use extracted legacy notes
    # not: notes=session.notes  # ❌ Would show raw JSON
)
```

### Issue 4: Some Fields Save, Others Don't

**Check which fields are missing:**
```bash
# Query database
cd backend
sqlite3 pxyc.db

SELECT json_extract(notes, '$.composite_note') FROM sessions 
WHERE id='<session_id>';
```

**Common cause:** Field name mismatch between frontend and backend.

Verify field names match exactly:
- Frontend sends: `interventions_used`
- Backend expects: `interventions_used`
- Database stores: `interventions_used`

## Data Structure Reference

### Database Storage (in `notes` field)
```json
{
  "composite_note": {
    "audio_transcript": "...",
    "mental_status_exam": {...},
    "risk_assessment": {...},
    "subjective_report": "...",
    "interventions_used": [...],
    "content_of_therapy": "...",
    "progress_toward_goals": "...",
    "clinical_summary": "..."
  },
  "legacy_notes": "Plain text notes for backward compatibility"
}
```

### API Response (GET endpoint)
```json
{
  "id": "...",
  "assessment": "...",
  "diagnosis": "...",
  "notes": "Plain text notes",
  "audio_transcript": "...",
  "mental_status_exam": {...},
  "risk_assessment": {...},
  "subjective_report": "...",
  "interventions_used": [...],
  "content_of_therapy": "...",
  "progress_toward_goals": "...",
  "clinical_summary": "..."
}
```

## Debug Mode

Add logging to see what's happening:

### Backend (in GET endpoint)
```python
import logging
logger = logging.getLogger(__name__)

# In get_clinical_documentation
logger.info(f"Session notes length: {len(session.notes) if session.notes else 0}")
logger.info(f"Composite note data keys: {composite_note_data.keys()}")
```

### Frontend (in useEffect)
```javascript
useEffect(() => {
  if (selectedSession) {
    console.log('Loading session:', selectedSession.id);
    console.log('Enhanced fields:', {
      hasAudio: !!selectedSession.audio_transcript,
      hasMSE: !!selectedSession.mental_status_exam,
      hasRisk: !!selectedSession.risk_assessment,
      hasInterventions: !!selectedSession.interventions_used,
    });
  }
}, [selectedSession?.id]);
```

## Still Not Working?

1. **Clear browser cache** (Ctrl+Shift+R)
2. **Check browser console** for JavaScript errors
3. **Check backend logs** for Python errors
4. **Verify database** has the composite_note structure
5. **Test with fresh session** (not old data)

## Files to Check

If something breaks, check these files in order:

1. `backend/app/api/clinical_documentation.py` - API endpoints
2. `frontend/src/components/EnhancedClinicalDocumentationDialog.jsx` - Dialog state
3. `frontend/src/pages/MedicalCoding.jsx` - Parent component
4. Database: `backend/pxyc.db` (or your clinic's DB)

## Contact

If you're still stuck after trying all the above, check:
- GitHub issues
- Backend logs: Look for exceptions in PUT/GET endpoints
- Frontend console: Look for network errors or state issues

