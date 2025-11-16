"""
Medical codes API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.medical_code_service import MedicalCodeService
from app.models.database_models import CodeType
from app.api.dependencies import get_current_clinic_id

router = APIRouter()

# Request/Response models
class MedicalCodeCreateRequest(BaseModel):
    code: str
    code_type: str
    description: str
    category: Optional[str] = None
    state: Optional[str] = None
    min_duration: Optional[int] = None
    max_duration: Optional[int] = None
    modifiers: Optional[List[str]] = None
    requirements: Optional[dict] = None

class MedicalCodeUpdateRequest(BaseModel):
    description: Optional[str] = None
    category: Optional[str] = None
    state: Optional[str] = None
    min_duration: Optional[int] = None
    max_duration: Optional[int] = None
    modifiers: Optional[List[str]] = None
    requirements: Optional[dict] = None
    is_active: Optional[bool] = None

class MedicalCodeResponse(BaseModel):
    id: str
    code: str
    code_type: str
    description: str
    category: Optional[str]
    state: Optional[str]
    is_state_specific: bool
    min_duration: Optional[int]
    max_duration: Optional[int]
    modifiers: Optional[List[str]]
    requirements: Optional[dict]
    is_active: bool
    created_at: str
    updated_at: str

class CodeSuggestionRequest(BaseModel):
    duration: int
    state: str
    service_type: Optional[str] = None

class CodeSuggestionResponse(BaseModel):
    suggested_cpt_code: Optional[str]
    duration: int
    state: str
    modifiers: List[str]


@router.post("/", response_model=MedicalCodeResponse)
async def create_medical_code(
    code_data: MedicalCodeCreateRequest, db: Session = Depends(get_db)
):
    """Create a new medical code"""
    try:
        clinic_id = get_current_clinic_id()
        medical_code_service = MedicalCodeService(db)

        # Convert to dict
        code_dict = code_data.dict()

        # Validate data
        errors = medical_code_service.validate_code_data(code_dict)
        if errors:
            raise HTTPException(status_code=400, detail=f"Validation errors: {', '.join(errors)}")

        code = medical_code_service.create_code(clinic_id, code_dict)

        return MedicalCodeResponse(
            id=code.id,
            code=code.code,
            code_type=code.code_type.value,
            description=code.description,
            category=code.category,
            state=code.state,
            is_state_specific=code.is_state_specific,
            min_duration=code.min_duration,
            max_duration=code.max_duration,
            modifiers=code.modifiers,
            requirements=code.requirements,
            is_active=code.is_active,
            created_at=code.created_at.isoformat(),
            updated_at=code.updated_at.isoformat()
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating medical code: {str(e)}")


@router.get("/{code_id}", response_model=MedicalCodeResponse)
async def get_medical_code(code_id: str, db: Session = Depends(get_db)):
    """Get medical code by ID"""
    clinic_id = get_current_clinic_id()
    medical_code_service = MedicalCodeService(db)
    code = medical_code_service.get_medical_code(code_id, clinic_id)

    if not code:
        raise HTTPException(status_code=404, detail="Medical code not found")

    return MedicalCodeResponse(
        id=code.id,
        code=code.code,
        code_type=code.code_type.value,
        description=code.description,
        category=code.category,
        state=code.state,
        is_state_specific=code.is_state_specific,
        min_duration=code.min_duration,
        max_duration=code.max_duration,
        modifiers=code.modifiers,
        requirements=code.requirements,
        is_active=code.is_active,
        created_at=code.created_at.isoformat(),
        updated_at=code.updated_at.isoformat()
    )


@router.get("/", response_model=List[MedicalCodeResponse])
async def list_medical_codes(
    skip: int = 0,
    limit: int = 100,
    code_type: Optional[str] = None,
    state: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """List medical codes with optional filtering"""
    clinic_id = get_current_clinic_id()
    medical_code_service = MedicalCodeService(db)

    if search:
        codes = medical_code_service.search_codes(clinic_id, search, code_type)
    elif code_type:
        codes = medical_code_service.get_codes_by_type(clinic_id, code_type, state)
    else:
        codes = medical_code_service.medical_code_repo.get_multi(clinic_id, skip, limit)

    return [
        MedicalCodeResponse(
            id=code.id,
            code=code.code,
            code_type=code.code_type.value,
            description=code.description,
            category=code.category,
            state=code.state,
            is_state_specific=code.is_state_specific,
            min_duration=code.min_duration,
            max_duration=code.max_duration,
            modifiers=code.modifiers,
            requirements=code.requirements,
            is_active=code.is_active,
            created_at=code.created_at.isoformat(),
            updated_at=code.updated_at.isoformat()
        )
        for code in codes
    ]


@router.get("/type/cpt", response_model=List[MedicalCodeResponse])
async def get_cpt_codes(
    state: Optional[str] = None,
    duration: Optional[int] = None,
    db: Session = Depends(get_db),
):
    """Get CPT codes with optional filtering"""
    clinic_id = get_current_clinic_id()
    medical_code_service = MedicalCodeService(db)
    codes = medical_code_service.get_cpt_codes(clinic_id, state, duration)

    return [
        MedicalCodeResponse(
            id=code.id,
            code=code.code,
            code_type=code.code_type.value,
            description=code.description,
            category=code.category,
            state=code.state,
            is_state_specific=code.is_state_specific,
            min_duration=code.min_duration,
            max_duration=code.max_duration,
            modifiers=code.modifiers,
            requirements=code.requirements,
            is_active=code.is_active,
            created_at=code.created_at.isoformat(),
            updated_at=code.updated_at.isoformat()
        )
        for code in codes
    ]


@router.get("/type/dsm", response_model=List[MedicalCodeResponse])
async def get_dsm_codes(state: Optional[str] = None, db: Session = Depends(get_db)):
    """Get DSM codes, optionally filtered by state"""
    clinic_id = get_current_clinic_id()
    medical_code_service = MedicalCodeService(db)
    codes = medical_code_service.get_dsm_codes(clinic_id, state)

    return [
        MedicalCodeResponse(
            id=code.id,
            code=code.code,
            code_type=code.code_type.value,
            description=code.description,
            category=code.category,
            state=code.state,
            is_state_specific=code.is_state_specific,
            min_duration=code.min_duration,
            max_duration=code.max_duration,
            modifiers=code.modifiers,
            requirements=code.requirements,
            is_active=code.is_active,
            created_at=code.created_at.isoformat(),
            updated_at=code.updated_at.isoformat()
        )
        for code in codes
    ]


@router.get("/type/icd", response_model=List[MedicalCodeResponse])
async def get_icd_codes(state: Optional[str] = None, db: Session = Depends(get_db)):
    """Get ICD codes, optionally filtered by state"""
    clinic_id = get_current_clinic_id()
    medical_code_service = MedicalCodeService(db)
    codes = medical_code_service.get_icd_codes(clinic_id, state)

    return [
        MedicalCodeResponse(
            id=code.id,
            code=code.code,
            code_type=code.code_type.value,
            description=code.description,
            category=code.category,
            state=code.state,
            is_state_specific=code.is_state_specific,
            min_duration=code.min_duration,
            max_duration=code.max_duration,
            modifiers=code.modifiers,
            requirements=code.requirements,
            is_active=code.is_active,
            created_at=code.created_at.isoformat(),
            updated_at=code.updated_at.isoformat()
        )
        for code in codes
    ]


@router.post("/suggest-cpt", response_model=CodeSuggestionResponse)
async def suggest_cpt_code(
    suggestion_data: CodeSuggestionRequest, db: Session = Depends(get_db)
):
    """Suggest CPT code for session duration and state"""
    try:
        clinic_id = get_current_clinic_id()
        medical_code_service = MedicalCodeService(db)

        suggested_code = medical_code_service.suggest_cpt_code_for_duration(
            clinic_id, 
            suggestion_data.duration, 
            suggestion_data.state
        )

        modifiers = []
        if suggested_code:
            modifiers = medical_code_service.get_modifiers_for_code(
                clinic_id, 
                suggested_code.code, 
                suggestion_data.state
            )

        return CodeSuggestionResponse(
            suggested_cpt_code=suggested_code.code if suggested_code else None,
            duration=suggestion_data.duration,
            state=suggestion_data.state,
            modifiers=modifiers
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error suggesting CPT code: {str(e)}")


@router.get("/modifiers/{cpt_code}")
async def get_modifiers_for_cpt_code(
    cpt_code: str, state: str, db: Session = Depends(get_db)
):
    """Get applicable modifiers for a CPT code"""
    try:
        clinic_id = get_current_clinic_id()
        medical_code_service = MedicalCodeService(db)
        modifiers = medical_code_service.get_modifiers_for_code(clinic_id, cpt_code, state)

        return {"cpt_code": cpt_code, "state": state, "modifiers": modifiers}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting modifiers: {str(e)}")


@router.put("/{code_id}", response_model=MedicalCodeResponse)
async def update_medical_code(
    code_id: str, code_data: MedicalCodeUpdateRequest, db: Session = Depends(get_db)
):
    """Update medical code"""
    try:
        clinic_id = get_current_clinic_id()
        medical_code_service = MedicalCodeService(db)

        # Convert to dict and filter out None values
        update_dict = {k: v for k, v in code_data.dict().items() if v is not None}

        code = medical_code_service.update_code(code_id, clinic_id, update_dict)

        if not code:
            raise HTTPException(status_code=404, detail="Medical code not found")

        return MedicalCodeResponse(
            id=code.id,
            code=code.code,
            code_type=code.code_type.value,
            description=code.description,
            category=code.category,
            state=code.state,
            is_state_specific=code.is_state_specific,
            min_duration=code.min_duration,
            max_duration=code.max_duration,
            modifiers=code.modifiers,
            requirements=code.requirements,
            is_active=code.is_active,
            created_at=code.created_at.isoformat(),
            updated_at=code.updated_at.isoformat()
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating medical code: {str(e)}")


@router.delete("/{code_id}")
async def delete_medical_code(code_id: str, db: Session = Depends(get_db)):
    """Delete medical code"""
    try:
        clinic_id = get_current_clinic_id()
        medical_code_service = MedicalCodeService(db)
        success = medical_code_service.delete_code(code_id, clinic_id)

        if not success:
            raise HTTPException(status_code=404, detail="Medical code not found")

        return {"message": "Medical code deleted successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting medical code: {str(e)}")


@router.post("/populate-initial")
async def populate_initial_codes(db: Session = Depends(get_db)):
    """Populate initial medical codes for clinic"""
    try:
        clinic_id = get_current_clinic_id()
        medical_code_service = MedicalCodeService(db)
        medical_code_service.populate_initial_codes(clinic_id)

        return {"message": "Initial medical codes populated successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error populating initial codes: {str(e)}")


@router.get("/statistics/dashboard")
async def get_code_statistics(db: Session = Depends(get_db)):
    """Get medical code statistics for dashboard"""
    clinic_id = get_current_clinic_id()
    medical_code_service = MedicalCodeService(db)
    return medical_code_service.get_code_statistics(clinic_id)
