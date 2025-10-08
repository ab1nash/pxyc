# Gazetteers - Dictionary Files for PHI Detection

## Overview

Gazetteers are dictionary files containing known sets of PHI values (names, places, etc.) used for entity recognition in the Safe Harbor de-identification pipeline.

## Directory Structure

```
gazetteers/
├── global/                    # Shared dictionaries for all tenants
│   ├── first_names_common.txt
│   ├── last_names_common.txt
│   ├── cities_us.txt
│   ├── states_us.txt
│   └── medical_eponyms.txt    # Exclusion list - NOT PHI
└── tenant_specific/           # Per-clinic dictionaries
    └── {tenant_id}_patient_names.txt
    └── {tenant_id}_provider_whitelist.txt
```

## File Format

- One entry per line
- Lowercase preferred (matching is case-insensitive)
- No special characters or comments
- UTF-8 encoding

## Global Gazetteers

### first_names_common.txt
Common first names from US census data. Used to detect patient/provider names.

### last_names_common.txt
Common last names from US census data.

### cities_us.txt
US city names. Must be removed per HIPAA (geographic subdivision).

### states_us.txt
US state names. These are ALLOWED by HIPAA but tracked for context.

### medical_eponyms.txt
**⚠️ CRITICAL EXCLUSION LIST - NEVER REDACT THESE**

Medical terms that look like names but are **NOT PHI**. These MUST be preserved for clinical accuracy.

**Purpose:** Prevent false positives
**Action:** Words in this list are **SKIPPED** - never flagged as names

**Examples:**
- ✅ "Patient has Parkinson's disease" → Keep "Parkinson" (medical term)
- ✅ "Diagnosed with Hodgkin's lymphoma" → Keep "Hodgkin" (medical term)
- ✅ "Alzheimer's dementia stage 2" → Keep "Alzheimer" (medical term)

**Without this list:** System would incorrectly flag these as patient names and redact them, destroying critical medical information.

## Tenant-Specific Gazetteers

### {tenant_id}_patient_names.txt
Names of patients specific to this clinic. **High recall** for this clinic's data.

### {tenant_id}_provider_whitelist.txt
Names of providers/doctors at this clinic. When `redact_provider_names=false`, these names will be preserved (pass-through) rather than redacted.

## Updating Gazetteers

1. Edit the appropriate file(s)
2. Trigger dynamic reload via admin endpoint (no restart needed)
3. Changes take effect for all new requests

## Security Notes

- **Never store** gazetteers in public repositories
- Tenant-specific lists contain **PHI metadata** - treat as sensitive
- Regular audits recommended to keep dictionaries current
