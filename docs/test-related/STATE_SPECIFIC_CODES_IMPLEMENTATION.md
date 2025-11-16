# State-Specific Medical Code Implementation

## Overview
Enhanced the DSM/ICD code update system to support state-specific codes for compliance with state-level billing requirements.

## Changes Made

### 1. Medical Code Update Service (`medical_code_update_service.py`)
- Added `state` parameter to `fetch_code_updates()` method
- Enhanced AI prompt to query for state-specific code requirements and variations
- Added `store_code_updates()` method to persist fetched codes to the database
- Stores codes with state information and `is_state_specific` flag

### 2. Code Update API Endpoint (`/api/v1/ai/medical-codes/fetch-updates`)
- Retrieves clinic's state from Organization table
- Passes state to the update service
- Automatically stores fetched codes in database (configurable via `store_codes` param)
- Returns storage counts and state information

### 3. Diagnosis Prediction Service (`diagnosis_prediction_service.py`)
- Added `state` parameter to `predict_diagnosis_codes()` method
- Added `db` parameter to constructor for database access
- Added `get_codes_from_database()` method to fetch state-specific codes from DB
- Supplements hardcoded mappings with dynamically stored codes

### 4. Diagnosis Prediction API (`/api/v1/ai/diagnosis/predict`)
- Retrieves clinic's state from Organization table
- Passes state and database session to prediction service
- AI suggestions now consider state-specific codes

### 5. Medical Code Service & API Endpoints
- Updated `get_dsm_codes()` and `get_icd_codes()` to accept optional `state` parameter
- Enhanced endpoints:
  - `GET /api/medical-codes/type/dsm?state=XX`
  - `GET /api/medical-codes/type/icd?state=XX`
- Filters return both state-specific and universal codes

## Database Schema
Existing `medical_codes` table already supports:
- `state` (String(2)): 2-letter state code or NULL for universal
- `is_state_specific` (Boolean): Flag for state-specific codes

## Usage

### Fetching Code Updates
```bash
POST /api/v1/ai/medical-codes/fetch-updates?store_codes=true
```
- Admin-only endpoint
- Automatically detects clinic's state from Organization
- Queries AI for both universal and state-specific codes
- Stores new codes, marks deprecated codes inactive, updates changed codes

### Getting State-Specific Codes in UI
```bash
GET /api/medical-codes/type/icd?state=CA
GET /api/medical-codes/type/dsm?state=NY
```
- Returns state-specific codes plus universal codes
- Used in medical coding tab for AI suggestions

### AI Diagnosis Prediction
```bash
POST /api/v1/ai/diagnosis/predict
```
- Automatically uses clinic's state for filtering
- AI considers state-specific requirements when suggesting codes

## Benefits
- Compliance with state Medicaid billing requirements
- State-specific code usage guidelines
- Regional diagnosis code preferences
- Improved claim acceptance rates
- Automatic code updates with state awareness

