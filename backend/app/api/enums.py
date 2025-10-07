"""
Enums API endpoints
"""
from fastapi import APIRouter
from app.models.database_models import CodeType, ClaimStatus

router = APIRouter()

@router.get("/service-types")
async def get_service_types():
    """Get suggested service types (not enforced, just common options)"""
    # Common service types - these are suggestions, not enforced
    common_service_types = [
        "Individual Therapy",
        "Group Therapy",
        "Family Therapy",
        "Crisis Intervention",
        "Telehealth",
        "Assessment",
        "Follow-up",
        "Medication Management",
        "Case Management"
    ]
    return {
        "service_types": [
            {
                "value": service_type,
                "label": service_type
            }
            for service_type in common_service_types
        ]
    }

@router.get("/code-types")
async def get_code_types():
    """Get all available code types"""
    return {
        "code_types": [
            {
                "value": code_type.value,
                "label": code_type.value
            }
            for code_type in CodeType
        ]
    }

@router.get("/claim-statuses")
async def get_claim_statuses():
    """Get all available claim statuses"""
    return {
        "claim_statuses": [
            {
                "value": status.value,
                "label": status.value.replace("_", " ").title()
            }
            for status in ClaimStatus
        ]
    }

@router.get("/all")
async def get_all_enums():
    """Get all enums in one response"""
    # Common service types - these are suggestions, not enforced
    common_service_types = [
        "Individual Therapy",
        "Group Therapy",
        "Family Therapy",
        "Crisis Intervention",
        "Telehealth",
        "Assessment",
        "Follow-up",
        "Medication Management",
        "Case Management"
    ]
    return {
        "service_types": [
            {
                "value": service_type,
                "label": service_type
            }
            for service_type in common_service_types
        ],
        "code_types": [
            {
                "value": code_type.value,
                "label": code_type.value
            }
            for code_type in CodeType
        ],
        "claim_statuses": [
            {
                "value": status.value,
                "label": status.value.replace("_", " ").title()
            }
            for status in ClaimStatus
        ]
    }
