# CMS-1500 Form Integration - Data Schema Documentation

## Overview
This document provides a comprehensive data schema structure for integrating CMS-1500 form auto-filling capabilities into the Pxyc behavioral health RCM system. The schema maps existing data models to CMS-1500 form fields and includes all available API endpoints for CRUD operations.

## Table of Contents
1. [Current System Data Models](#current-system-data-models)
2. [CMS-1500 Form Field Mapping](#cms-1500-form-field-mapping)
3. [API Endpoints Reference](#api-endpoints-reference)
4. [Data Schema Structure](#data-schema-structure)
5. [Integration Recommendations](#integration-recommendations)

---

## Current System Data Models

### Core Entities

#### 1. User Model
```json
{
  "id": "string (UUID)",
  "username": "string (50 chars, unique)",
  "email": "string (255 chars, unique)",
  "full_name": "string (200 chars)",
  "role": "enum (admin|doctor|biller)",
  "is_active": "boolean",
  "phone": "string (20 chars)",
  "license_number": "string (50 chars)",
  "specialization": "string (100 chars)",
  "clinic_id": "string",
  "last_login": "datetime",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

#### 2. Patient Model
```json
{
  "id": "string (UUID)",
  "clinic_id": "string",
  "created_by": "string (FK to users.id)",
  
  "demographics": {
    "first_name": "string (100 chars)",
    "last_name": "string (100 chars)",
    "date_of_birth": "string (YYYY-MM-DD)",
    "gender": "string (M|F|O|U)",
    "phone": "string (20 chars)",
    "email": "string (255 chars)",
    "address": "text",
    "city": "string (100 chars)",
    "state": "string (2 chars, US state code)",
    "zip_code": "string (10 chars)"
  },
  
  "insurance": {
    "insurance_name": "string (200 chars)",
    "policy_number": "string (50 chars)",
    "group_number": "string (50 chars)",
    "subscriber_id": "string (50 chars)",
    "relationship_to_subscriber": "string (self|spouse|child|other)",
    "effective_date": "string (YYYY-MM-DD)",
    "expiration_date": "string (YYYY-MM-DD)"
  },
  
  "notes": "text",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

#### 3. Session Model
```json
{
  "id": "string (UUID)",
  "patient_id": "string (FK to patients.id)",
  "doctor_id": "string (FK to users.id)",
  "clinic_id": "string",
  
  "session_details": {
    "session_date": "datetime",
    "duration": "integer (minutes)",
    "service_type": "string (50 chars)",
    "is_telehealth": "boolean"
  },
  
  "clinical_documentation": {
    "assessment": "text",
    "diagnosis": "text",
    "treatment_plan": "text",
    "notes": "text"
  },
  
  "coding": {
    "cpt_code": "string (10 chars)",
    "cpt_code_manual": "boolean",
    "dsm_codes": "json array",
    "icd_codes": "json array",
    "modifiers": "json array"
  },
  
  "status": {
    "is_coded": "boolean",
    "is_ready_for_claim": "boolean"
  },
  
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

#### 4. Claim Model
```json
{
  "id": "string (UUID)",
  "session_id": "string (FK to sessions.id)",
  "patient_id": "string (FK to patients.id)",
  "clinic_id": "string",
  
  "claim_details": {
    "claim_number": "string (50 chars, unique)",
    "status": "enum (draft|submitted|approved|denied|pending)"
  },
  
  "codes": {
    "cpt_codes": "json array",
    "dsm_codes": "json array",
    "icd_codes": "json array",
    "modifiers": "json array"
  },
  
  "financial": {
    "claim_amount": "float",
    "approved_amount": "float",
    "patient_responsibility": "float"
  },
  
  "insurance": {
    "insurance_claim_id": "string (50 chars)",
    "payer_name": "string (200 chars)"
  },
  
  "dates": {
    "submitted_date": "datetime",
    "approved_date": "datetime",
    "denied_date": "datetime"
  },
  
  "denial_appeal": {
    "denial_reason": "text",
    "appeal_submitted_date": "datetime",
    "appeal_resolution_date": "datetime",
    "appeal_outcome": "string (50 chars)"
  },
  
  "notes": "text",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

#### 5. Medical Code Model
```json
{
  "id": "string (UUID)",
  "clinic_id": "string",
  "code": "string (20 chars)",
  "code_type": "enum (cpt|dsm|icd|hcpcs)",
  "description": "text",
  "category": "string (100 chars)",
  "state": "string (2 chars)",
  "is_state_specific": "boolean",
  "min_duration": "integer (minutes)",
  "max_duration": "integer (minutes)",
  "modifiers": "json array",
  "requirements": "json object",
  "is_active": "boolean",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

#### 6. Pre-Authorization Model
```json
{
  "id": "string (UUID)",
  "patient_id": "string (FK to patients.id)",
  "clinic_id": "string",
  "auth_number": "string (50 chars)",
  "service_type": "string (50 chars)",
  "approved_sessions": "integer",
  "used_sessions": "integer",
  "start_date": "string (YYYY-MM-DD)",
  "end_date": "string (YYYY-MM-DD)",
  "is_active": "boolean",
  "payer_name": "string (200 chars)",
  "notes": "text",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

---

## CMS-1500 Form Field Mapping

### CMS-1500 Form Structure to Current System Mapping

#### Patient Information (Fields 1-13)
| CMS-1500 Field | Current System Field | Data Type | Required |
|----------------|---------------------|-----------|----------|
| 1. Medicare/Medicaid/Other | `patient.insurance.insurance_name` | string | Yes |
| 2. Patient's Name | `patient.demographics.first_name + last_name` | string | Yes |
| 3. Patient's Birth Date | `patient.demographics.date_of_birth` | date | Yes |
| 4. Patient's Sex | `patient.demographics.gender` | enum | Yes |
| 5. Patient's Address | `patient.demographics.address` | text | Yes |
| 6. Patient's City | `patient.demographics.city` | string | Yes |
| 7. Patient's State | `patient.demographics.state` | string | Yes |
| 8. Patient's ZIP | `patient.demographics.zip_code` | string | Yes |
| 9. Patient's Phone | `patient.demographics.phone` | string | No |
| 10. Patient's Relationship to Insured | `patient.insurance.relationship_to_subscriber` | enum | Yes |
| 11. Insured's Name | `patient.insurance.subscriber_name` | string | Yes |
| 12. Patient's Birth Date | `patient.demographics.date_of_birth` | date | Yes |
| 13. Insured's Policy Number | `patient.insurance.policy_number` | string | Yes |

#### Provider Information (Fields 14-33)
| CMS-1500 Field | Current System Field | Data Type | Required |
|----------------|---------------------|-----------|----------|
| 14. Date of Current Illness | `session.session_date` | datetime | Yes |
| 15. Other Date | `session.session_date` | datetime | Yes |
| 16. Dates Unable to Work | N/A | - | No |
| 17. Name of Referring Provider | `session.referring_provider` | string | No |
| 18. Hospitalization Dates | N/A | - | No |
| 19. Reserved for Local Use | N/A | - | No |
| 20. Outside Lab? | `session.is_telehealth` | boolean | No |
| 21. Diagnosis or Nature of Illness | `session.diagnosis` | text | Yes |
| 22. Medicaid Resubmission | N/A | - | No |
| 23. Prior Authorization Number | `pre_auth.auth_number` | string | No |
| 24. Service Date | `session.session_date` | datetime | Yes |
| 25. Place of Service | `session.place_of_service` | string | Yes |
| 26. Emergency | `session.is_emergency` | boolean | No |
| 27. Diagnosis Code | `session.icd_codes` | json array | Yes |
| 28. Charges | `claim.claim_amount` | float | Yes |
| 29. Days or Units | `session.duration` | integer | Yes |
| 30. Federal Tax ID | `clinic.tax_id` | string | Yes |
| 31. Patient's Account No. | `patient.id` | string | Yes |
| 32. Service Facility | `clinic.name` | string | Yes |
| 33. Billing Provider | `user.full_name` | string | Yes |

#### Additional Fields (34-81)
| CMS-1500 Field | Current System Field | Data Type | Required |
|----------------|---------------------|-----------|----------|
| 34. Service Code | `session.cpt_code` | string | Yes |
| 35. Modifier | `session.modifiers` | json array | No |
| 36. Diagnosis Code | `session.icd_codes` | json array | Yes |
| 37. Charges | `claim.claim_amount` | float | Yes |
| 38. Days or Units | `session.duration` | integer | Yes |
| 39-81. Additional Service Lines | Similar to 34-38 | - | No |

---

## API Endpoints Reference

### Authentication Endpoints
- `POST /auth/login` - User login
- `POST /auth/refresh` - Refresh access token
- `POST /auth/logout` - User logout

### User Management
- `POST /users/` - Create user
- `GET /users/{user_id}` - Get user by ID
- `PUT /users/{user_id}` - Update user
- `DELETE /users/{user_id}` - Delete user
- `GET /users/` - List users

### Patient Management
- `POST /patients/` - Create patient
- `GET /patients/{patient_id}` - Get patient by ID
- `PUT /patients/{patient_id}` - Update patient
- `DELETE /patients/{patient_id}` - Delete patient
- `GET /patients/` - List patients

### Session Management
- `POST /sessions/` - Create session
- `GET /sessions/{session_id}` - Get session by ID
- `PUT /sessions/{session_id}` - Update session
- `DELETE /sessions/{session_id}` - Delete session
- `GET /sessions/` - List sessions

### Claim Management
- `POST /claims/` - Create claim
- `POST /claims/from-session/{session_id}` - Create claim from session
- `GET /claims/{claim_id}` - Get claim by ID
- `PUT /claims/{claim_id}` - Update claim
- `DELETE /claims/{claim_id}` - Delete claim
- `GET /claims/` - List claims

### Medical Code Management
- `POST /medical-codes/` - Create medical code
- `GET /medical-codes/{code_id}` - Get medical code by ID
- `PUT /medical-codes/{code_id}` - Update medical code
- `DELETE /medical-codes/{code_id}` - Delete medical code
- `GET /medical-codes/` - List medical codes
- `POST /medical-codes/suggest` - Get code suggestions

### Clinical Documentation
- `POST /clinical-documentation/{session_id}` - Add clinical documentation
- `GET /clinical-documentation/{session_id}` - Get clinical documentation
- `PUT /clinical-documentation/{session_id}` - Update clinical documentation

### Enum/Reference Data
- `GET /enums/service-types` - Get service types
- `GET /enums/code-types` - Get code types
- `GET /enums/claim-statuses` - Get claim statuses
- `GET /enums/all` - Get all enums

---

## Data Schema Structure

### Complete CMS-1500 Data Schema
```json
{
  "cms1500_form": {
    "form_metadata": {
      "form_type": "CMS-1500",
      "version": "02/12",
      "clinic_id": "string",
      "created_at": "datetime",
      "updated_at": "datetime"
    },
    
    "patient_information": {
      "patient_name": {
        "first": "string",
        "middle": "string",
        "last": "string"
      },
      "patient_address": {
        "street": "string",
        "city": "string",
        "state": "string",
        "zip": "string"
      },
      "date_of_birth": "date",
      "gender": "string",
      "phone": "string",
      "relationship_to_insured": "string"
    },
    
    "insured_information": {
      "insured_name": {
        "first": "string",
        "middle": "string",
        "last": "string"
      },
      "policy_number": "string",
      "group_number": "string",
      "insured_address": {
        "street": "string",
        "city": "string",
        "state": "string",
        "zip": "string"
      },
      "date_of_birth": "date",
      "gender": "string",
      "employer": "string",
      "insurance_plan_name": "string"
    },
    
    "claim_details": {
      "date_of_current_illness": "date",
      "date_of_service": "date",
      "place_of_service": "string",
      "diagnosis_codes": ["string"],
      "procedures": [
        {
          "cpt_code": "string",
          "modifier": "string",
          "charges": "number",
          "units": "integer",
          "rendering_provider": {
            "npi": "string",
            "name": {
              "first": "string",
              "middle": "string",
              "last": "string"
            }
          }
        }
      ],
      "total_charge": "number",
      "amount_paid": "number",
      "balance_due": "number"
    },
    
    "billing_provider": {
      "npi": "string",
      "tax_id": "string",
      "name": {
        "first": "string",
        "middle": "string",
        "last": "string"
      },
      "address": {
        "street": "string",
        "city": "string",
        "state": "string",
        "zip": "string"
      },
      "phone": "string"
    }
  }
}
```

### Data Validation Rules
```json
{
  "validation_rules": {
    "required_fields": [
      "patient_information.patient_name.first",
      "patient_information.patient_name.last",
      "patient_information.date_of_birth",
      "patient_information.gender",
      "insured_information.policy_number",
      "claim_details.date_of_service",
      "claim_details.procedures[0].cpt_code",
      "billing_provider.npi",
      "billing_provider.tax_id"
    ],
    
    "format_requirements": {
      "date_of_birth": "YYYY-MM-DD",
      "date_of_service": "YYYY-MM-DD",
      "gender": "M|F|O|U",
      "state": "2-character US state code",
      "zip": "5 or 9 digit format",
      "phone": "10 or 11 digit format",
      "npi": "10 digit numeric",
      "tax_id": "9 digit numeric"
    },
    
    "business_rules": {
      "cpt_codes": "Must be valid CPT codes",
      "icd_codes": "Must be valid ICD-10 codes",
      "modifiers": "Must be valid CPT modifiers",
      "charges": "Must be positive number",
      "units": "Must be positive integer",
      "date_of_service": "Cannot be in the future"
    }
  }
}
```

---

## Integration Recommendations

### 1. Data Mapping Strategy
- Create a mapping service that transforms current system data to CMS-1500 format
- Implement validation to ensure all required CMS-1500 fields are populated
- Handle missing data gracefully with appropriate defaults or prompts

### 2. API Enhancements
- Add CMS-1500 specific endpoints for form generation and validation
- Implement batch processing for multiple claims
- Add form preview functionality before submission

### 3. Data Completeness
- Identify gaps in current data model for CMS-1500 requirements
- Add missing fields to existing models
- Implement data enrichment workflows

### 4. Validation and Error Handling
- Implement comprehensive validation for CMS-1500 requirements
- Add specific error messages for missing or invalid data
- Create data quality reports

### 5. Integration Points
- Session → Claim → CMS-1500 form generation
- Real-time validation during data entry
- Automated form population from existing data
- Export functionality for external systems

### 6. Compliance Considerations
- HIPAA compliance for all data handling
- Audit logging for form generation and submission
- Data retention policies
- Security measures for sensitive information

---

## Next Steps

1. **Review and validate** the current data model against CMS-1500 requirements
2. **Identify missing fields** and plan data model extensions
3. **Implement mapping service** for data transformation
4. **Create CMS-1500 specific API endpoints**
5. **Develop validation framework** for form completeness
6. **Test integration** with sample data
7. **Implement form generation** and export functionality

This schema provides a comprehensive foundation for integrating CMS-1500 form capabilities into the existing Pxyc system while maintaining data integrity and compliance requirements.
