# Data Model Architecture & Mitigation Strategy

## Problem: Model Proliferation

**Current State:**
```
1. SQLAlchemy ORM Models (database_models.py, organization.py, etc.)
2. Pydantic Domain Models (Patient, User - extending BaseDataModel)
3. Pydantic Schemas (Demographics, InsuranceInfo - validation only)
4. FHIR Resources (fhir.resources library - interoperability)
5. API DTOs (API request/response models)
6. Canonical Models (CanonicalClaimModel - normalized)
```

**Issue:** 6 different representations of similar data → confusion, duplication, maintenance burden

---

## Proposed Architecture: Clear Layer Separation

```
┌─────────────────────────────────────────────────────────────┐
│                    API Layer (DTOs)                          │
│  - Request/Response models                                   │
│  - Simple Pydantic models                                    │
└────────────────┬────────────────────────────────────────────┘
                 │ (API mappers)
┌────────────────▼────────────────────────────────────────────┐
│                  Service Layer (Domain Models)               │
│  - Pydantic models (Patient, User, Claim)                   │
│  - Business logic & validation                               │
│  - Extend BaseDataModel                                      │
└────────────────┬────────────────────────────────────────────┘
                 │ (Repository pattern)
┌────────────────▼────────────────────────────────────────────┐
│            Persistence Layer (SQLAlchemy ORM)                │
│  - database_models.py (User, Session, Claim tables)         │
│  - FHIR models (Organization, Provider, Payer, etc.)        │
└────────────────┬────────────────────────────────────────────┘
                 │ (FHIR builders)
┌────────────────▼────────────────────────────────────────────┐
│              Interoperability Layer (FHIR)                   │
│  - fhir.resources (Patient, Practitioner, etc.)             │
│  - Da Vinci bundles for external systems                    │
└─────────────────────────────────────────────────────────────┘
```

---

## Mitigation Strategies

### 1. **Mapper Layer** (Immediate - Low Effort)
Create explicit translation functions between layers:

```python
# app/mappers/model_mappers.py

def sqlalchemy_to_domain(db_model) -> DomainModel:
    """SQLAlchemy → Pydantic domain model"""
    return DomainModel(**db_model.__dict__)

def domain_to_sqlalchemy(domain_model, db_model_class):
    """Pydantic domain → SQLAlchemy"""
    return db_model_class(**domain_model.dict())

def domain_to_fhir(domain_model) -> FHIRResource:
    """Pydantic domain → FHIR (use builders)"""
    return PatientBuilder().build(domain_model)
```

**Benefit:** Explicit, searchable, testable conversions

---

### 2. **Repository Pattern** (Medium Effort - High Value)
Abstract all database access:

```python
# app/repositories/patient_repository.py

class PatientRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, patient_id: str) -> Patient:
        """Returns domain model (Pydantic)"""
        db_patient = self.db.query(DBPatient).filter_by(id=patient_id).first()
        return self._to_domain(db_patient)
    
    def save(self, patient: Patient) -> Patient:
        """Accepts domain model"""
        db_patient = self._to_db(patient)
        self.db.add(db_patient)
        self.db.commit()
        return self._to_domain(db_patient)
    
    def _to_domain(self, db_model) -> Patient:
        """Private mapper"""
        pass
```

**Benefit:** 
- Service layer never sees SQLAlchemy
- Easy to mock for testing
- Centralized conversion logic

---

### 3. **Consolidate Similar Models** (High Effort - Clean)

**Before:**
```
- app/models/patient.py (Pydantic BaseDataModel)
- app/models/database_models.py (SQLAlchemy User, Session, Claim)
- app/models/organization.py (SQLAlchemy)
```

**After:**
```
app/domain/               # Domain models (Pydantic)
  ├── patient.py
  ├── session.py
  └── claim.py

app/persistence/          # Database models (SQLAlchemy)
  ├── patient_db.py
  ├── session_db.py
  ├── claim_db.py
  ├── organization_db.py (FHIR entities)
  └── provider_db.py

app/repositories/         # Data access
  ├── patient_repository.py
  └── session_repository.py

app/fhir/builders/        # FHIR translation
  ├── patient_builder.py
  └── practitioner_builder.py
```

---

### 4. **Protocol/Interface Definitions** (Type Safety)

```python
# app/interfaces/storable.py

from typing import Protocol

class Storable(Protocol):
    """Anything that can be persisted"""
    id: str
    clinic_id: str
    
    def to_dict(self) -> dict: ...

class FHIRConvertible(Protocol):
    """Anything that can become FHIR"""
    def to_fhir(self) -> FHIRResource: ...
```

**Benefit:** Type hints guide conversions

---

## Recommended Action Plan

### Phase 1 (Immediate - This PR)
✅ Keep current structure (don't refactor during FHIR implementation)
✅ Add FHIR builders in `app/fhir/builders/` (already planned)
✅ Create mapper utilities in `app/fhir/mappers/` for Pxyc → FHIR

### Phase 2 (After FHIR MVP)
- Create `app/mappers/` with explicit conversion functions
- Document "which model to use when" guide

### Phase 3 (Technical Debt Sprint)
- Implement Repository pattern
- Consolidate SQLAlchemy models into `app/persistence/`
- Move Pydantic domain models to `app/domain/`

---

## Decision Guide: Which Model When?

**Use SQLAlchemy** when:
- ✅ Querying database
- ✅ Persisting data
- ✅ Database migrations

**Use Pydantic Domain Models** when:
- ✅ Business logic
- ✅ Service layer operations
- ✅ Validation

**Use FHIR Resources** when:
- ✅ External API calls (payer integration)
- ✅ Interoperability
- ✅ Da Vinci workflows

**Use API DTOs** when:
- ✅ HTTP request/response
- ✅ Different from internal model
- ✅ API versioning

---

## Concrete Example: Patient Flow

```python
# 1. API receives request
@router.post("/patients")
def create_patient(request: PatientCreateRequest):  # ← API DTO
    
    # 2. Convert to domain model
    patient = Patient(                              # ← Pydantic domain
        demographics=request.demographics,
        insurance=request.insurance
    )
    
    # 3. Service layer validates
    if not patient.validate_data():
        raise ValidationError()
    
    # 4. Repository persists
    repo = PatientRepository(db)
    saved = repo.save(patient)                      # ← Converts to SQLAlchemy internally
    
    # 5. (Optional) FHIR export
    if needs_fhir:
        fhir_patient = PatientBuilder().build(saved)  # ← FHIR resource
        send_to_payer(fhir_patient)
    
    # 6. Return DTO
    return PatientResponse.from_domain(saved)       # ← API DTO
```

---

## Current FHIR Implementation Decision

**For FHIR implementation:**
- SQLAlchemy models (Organization, Provider, etc.) → Database layer
- FHIR Builders → Use existing Pydantic domain models as input
- No refactoring of existing models
- Clear mapper layer in `app/fhir/mappers/`

**Example:**
```python
# Input: Pxyc domain model or SQLAlchemy
# Output: FHIR resource

class PatientBuilder:
    def build(self, pxyc_patient: Union[Patient, DBPatient]) -> FHIRPatient:
        # Handle both gracefully
        if isinstance(pxyc_patient, DBPatient):
            pxyc_patient = self._to_domain(pxyc_patient)
        
        return FHIRPatient(
            name=[HumanName(
                family=pxyc_patient.demographics.last_name,
                given=[pxyc_patient.demographics.first_name]
            )],
            # ...
        )
```

---

## Long-term Vision

**Ideal state (6-12 months):**
```
Clear separation:
- app/domain/           → Business logic (Pydantic)
- app/persistence/      → Database (SQLAlchemy)
- app/repositories/     → Data access abstraction
- app/fhir/            → External interoperability
- app/api/             → HTTP interface
```

**Benefits:**
- Each model has ONE clear purpose
- Easy to find where to make changes
- Testable in isolation
- New developers understand quickly

