"""
Patient API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.services.patient_service import PatientService
from app.core.data_core.data_schema import Demographics, InsuranceInfo, PreAuthorization
from app.core.auth_core.auth_middleware import (
    get_current_auth_context,
    get_db_for_auth_context,
    AuthContext,
)

router = APIRouter()

# Request/Response models
class PatientCreateRequest(BaseModel):
    demographics: Demographics
    insurance: InsuranceInfo
    notes: Optional[str] = None

class PatientUpdateRequest(BaseModel):
    demographics: Optional[Demographics] = None
    insurance: Optional[InsuranceInfo] = None
    notes: Optional[str] = None

class PatientResponse(BaseModel):
    id: str
    demographics: Demographics
    insurance: InsuranceInfo
    pre_auths: List[PreAuthorization]
    notes: Optional[str]
    created_at: str
    updated_at: str


@router.post("/", response_model=PatientResponse)
async def create_patient(
    patient_data: PatientCreateRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Create a new patient"""
    try:
        clinic_id = auth_context.clinic_id
        patient_service = PatientService(db)

        # Convert Pydantic models to dict and flatten
        patient_dict = {
            **patient_data.demographics.dict(),
            **patient_data.insurance.dict(),
            "notes": patient_data.notes,
        }

        # Validate data
        errors = patient_service.validate_patient_data(patient_dict)
        if errors:
            raise HTTPException(
                status_code=422, detail=f"Validation errors: {', '.join(errors)}"
            )

        patient = patient_service.create_patient(clinic_id, patient_dict)

        return PatientResponse(
            id=patient.id,
            demographics=Demographics(
                first_name=patient.first_name,
                last_name=patient.last_name,
                date_of_birth=patient.date_of_birth,
                gender=patient.gender,
                phone=patient.phone,
                email=patient.email,
                address=patient.address,
                city=patient.city,
                state=patient.state,
                zip_code=patient.zip_code,
            ),
            insurance=InsuranceInfo(
                insurance_name=patient.insurance_name,
                policy_number=patient.policy_number,
                group_number=patient.group_number,
                subscriber_id=patient.subscriber_id,
                relationship_to_subscriber=patient.relationship_to_subscriber,
                effective_date=patient.effective_date,
                expiration_date=(
                    patient.expiration_date if patient.expiration_date else None
                ),
            ),
            pre_auths=[],  # Will be populated separately
            notes=patient.notes,
            created_at=patient.created_at.isoformat(),
            updated_at=patient.updated_at.isoformat(),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating patient: {str(e)}")


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: str,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get patient by ID"""
    clinic_id = auth_context.clinic_id
    patient_service = PatientService(db)
    patient = patient_service.get_patient(patient_id, clinic_id)

    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    # Get pre-authorizations for this patient
    pre_auths = patient_service.get_patient_pre_auths(
        patient_id, clinic_id, active_only=False
    )

    print(f"DEBUG: Found {len(pre_auths)} pre-auths for patient {patient_id}")
    for i, pa in enumerate(pre_auths):
        print(f"DEBUG: Pre-auth {i}: {pa.auth_number} - {pa.service_type}")

    # Convert pre-auths to the expected format
    pre_auths_list = []
    for pa in pre_auths:
        pre_auths_list.append(
            PreAuthorization(
                id=pa.id,
                auth_number=pa.auth_number,
                service_type=pa.service_type,
                approved_sessions=pa.approved_sessions,
                used_sessions=pa.used_sessions,
                start_date=pa.start_date,
                end_date=pa.end_date,
                is_active=pa.is_active,
                payer_name=pa.payer_name,
                created_at=pa.created_at.isoformat() if pa.created_at else None,
                updated_at=pa.updated_at.isoformat() if pa.updated_at else None,
            )
        )

    return PatientResponse(
        id=patient.id,
        demographics=Demographics(
            first_name=patient.first_name,
            last_name=patient.last_name,
            date_of_birth=patient.date_of_birth,
            gender=patient.gender,
            phone=patient.phone,
            email=patient.email,
            address=patient.address,
            city=patient.city,
            state=patient.state,
            zip_code=patient.zip_code,
        ),
        insurance=InsuranceInfo(
            insurance_name=patient.insurance_name,
            policy_number=patient.policy_number,
            group_number=patient.group_number,
            subscriber_id=patient.subscriber_id,
            relationship_to_subscriber=patient.relationship_to_subscriber,
            effective_date=patient.effective_date,
            expiration_date=(
                patient.expiration_date if patient.expiration_date else None
            ),
        ),
        pre_auths=pre_auths_list,
        notes=patient.notes,
        created_at=patient.created_at.isoformat(),
        updated_at=patient.updated_at.isoformat(),
    )


@router.get("/", response_model=List[PatientResponse])
async def list_patients(
    skip: int = 0,
    limit: int = 100,
    include_pre_auths: bool = True,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """List all patients for a clinic"""
    clinic_id = auth_context.clinic_id
    patient_service = PatientService(db)

    if include_pre_auths:
        # Get patients with pre-auths included
        patients_data = patient_service.get_patients_with_pre_auths(
            clinic_id, skip, limit
        )

        return [
            PatientResponse(
                id=patient["id"],
                demographics=Demographics(**patient["demographics"]),
                insurance=InsuranceInfo(**patient["insurance"]),
                pre_auths=[PreAuthorization(**pa) for pa in patient["pre_auths"]],
                notes=patient["notes"],
                created_at=patient["created_at"],
                updated_at=patient["updated_at"],
            )
            for patient in patients_data
        ]
    else:
        # Original behavior without pre-auths
        patients = patient_service.get_patients(clinic_id, skip, limit)
        return [
            PatientResponse(
                id=patient.id,
                demographics=Demographics(
                    first_name=patient.first_name,
                    last_name=patient.last_name,
                    date_of_birth=patient.date_of_birth,
                    gender=patient.gender,
                    phone=patient.phone,
                    email=patient.email,
                    address=patient.address,
                    city=patient.city,
                    state=patient.state,
                    zip_code=patient.zip_code,
                ),
                insurance=InsuranceInfo(
                    insurance_name=patient.insurance_name,
                    policy_number=patient.policy_number,
                    group_number=patient.group_number,
                    subscriber_id=patient.subscriber_id,
                    relationship_to_subscriber=patient.relationship_to_subscriber,
                    effective_date=patient.effective_date,
                    expiration_date=patient.expiration_date,
                ),
                pre_auths=[],  # Empty when not including pre-auths
                notes=patient.notes,
                created_at=patient.created_at.isoformat(),
                updated_at=patient.updated_at.isoformat(),
            )
            for patient in patients
        ]


@router.put("/{patient_id}", response_model=PatientResponse)
async def update_patient(
    patient_id: str,
    patient_data: PatientUpdateRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Update patient information"""
    try:
        clinic_id = auth_context.clinic_id
        patient_service = PatientService(db)

        # Convert Pydantic models to dict and flatten
        update_dict = {}
        if patient_data.demographics:
            update_dict.update(patient_data.demographics.dict())
        if patient_data.insurance:
            update_dict.update(patient_data.insurance.dict())
        if patient_data.notes is not None:
            update_dict["notes"] = patient_data.notes

        # Skip validation for partial updates (only notes)
        # Full validation only needed when demographics or insurance are provided
        if patient_data.demographics or patient_data.insurance:
            errors = patient_service.validate_patient_data(update_dict)
            if errors:
                raise HTTPException(
                    status_code=422, detail=f"Validation errors: {', '.join(errors)}"
                )

        patient = patient_service.update_patient(patient_id, clinic_id, update_dict)

        if not patient:
            raise HTTPException(status_code=404, detail="Patient not found")

        return PatientResponse(
            id=patient.id,
            demographics=Demographics(
                first_name=patient.first_name,
                last_name=patient.last_name,
                date_of_birth=patient.date_of_birth,
                gender=patient.gender,
                phone=patient.phone,
                email=patient.email,
                address=patient.address,
                city=patient.city,
                state=patient.state,
                zip_code=patient.zip_code,
            ),
            insurance=InsuranceInfo(
                insurance_name=patient.insurance_name,
                policy_number=patient.policy_number,
                group_number=patient.group_number,
                subscriber_id=patient.subscriber_id,
                relationship_to_subscriber=patient.relationship_to_subscriber,
                effective_date=patient.effective_date,
                expiration_date=patient.expiration_date,
            ),
            pre_auths=[],  # Will be populated separately
            notes=patient.notes,
            created_at=patient.created_at.isoformat(),
            updated_at=patient.updated_at.isoformat(),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating patient: {str(e)}")


@router.delete("/{patient_id}")
async def delete_patient(
    patient_id: str,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Delete patient"""
    clinic_id = auth_context.clinic_id
    patient_service = PatientService(db)
    success = patient_service.delete_patient(patient_id, clinic_id)

    if not success:
        raise HTTPException(status_code=404, detail="Patient not found")

    return {"message": "Patient deleted successfully"}


@router.get("/{patient_id}/pre-auths", response_model=List[PreAuthorization])
async def get_patient_pre_auths(
    patient_id: str,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Get patient's pre-authorizations"""
    clinic_id = auth_context.clinic_id
    patient_service = PatientService(db)
    pre_auths = patient_service.get_patient_pre_auths(patient_id, clinic_id)

    if pre_auths is None:
        raise HTTPException(status_code=404, detail="Patient not found")

    return pre_auths


@router.post("/{patient_id}/pre-auths", response_model=PreAuthorization)
async def add_pre_auth(
    patient_id: str,
    pre_auth: PreAuthorization,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Add pre-authorization to patient"""
    try:
        clinic_id = auth_context.clinic_id
        patient_service = PatientService(db)

        # Convert Pydantic model to dict
        pre_auth_dict = pre_auth.dict()

        # Validate data
        if not pre_auth.validate_data():
            raise HTTPException(
                status_code=422, detail="Invalid pre-authorization data"
            )

        result = patient_service.add_pre_authorization(
            patient_id, clinic_id, pre_auth_dict
        )

        if not result:
            raise HTTPException(status_code=404, detail="Patient not found")

        return pre_auth

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error adding pre-authorization: {str(e)}")


@router.put("/{patient_id}/pre-auths/{pre_auth_id}", response_model=PreAuthorization)
async def update_pre_auth(
    patient_id: str,
    pre_auth_id: str,
    pre_auth: PreAuthorization,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Update pre-authorization for patient"""
    try:
        clinic_id = auth_context.clinic_id
        patient_service = PatientService(db)

        # Convert Pydantic model to dict
        pre_auth_dict = pre_auth.dict()

        # Validate data
        if not pre_auth.validate_data():
            raise HTTPException(
                status_code=422, detail="Invalid pre-authorization data"
            )

        result = patient_service.update_pre_authorization(
            patient_id, pre_auth_id, clinic_id, pre_auth_dict
        )

        if not result:
            raise HTTPException(status_code=404, detail="Pre-authorization not found")

        return pre_auth

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error updating pre-authorization: {str(e)}"
        )


@router.delete("/{patient_id}/pre-auths/{pre_auth_id}")
async def delete_pre_auth(
    patient_id: str,
    pre_auth_id: str,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """Delete pre-authorization for patient"""
    try:
        clinic_id = auth_context.clinic_id
        patient_service = PatientService(db)

        result = patient_service.delete_pre_authorization(
            patient_id, pre_auth_id, clinic_id
        )

        if not result:
            raise HTTPException(status_code=404, detail="Pre-authorization not found")

        return {"message": "Pre-authorization deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error deleting pre-authorization: {str(e)}"
        )
