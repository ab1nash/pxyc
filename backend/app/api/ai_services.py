"""
AI Services API Endpoints
Unified API for all AI-powered features
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

from app.database import get_db
from app.core.auth_core.auth_middleware import (
    get_current_auth_context,
    get_db_for_auth_context,
    AuthContext,
)
from app.services.ai.cpt_prediction_service import CPTPredictionService
from app.services.ai.diagnosis_prediction_service import DiagnosisPredictionService
from app.services.ai.rules_engine_service import RulesEngineService
from app.services.ai.denial_prediction_service import DenialPredictionService
from app.services.ai.rule_generator_service import RuleGeneratorService
from app.services.ai_management_service import AIManagementService
from app.models.questionnaire import CompositeClinicalNote
from app.models.billing_rule import BillingRule, RuleType, RuleStatus
import uuid

router = APIRouter(prefix="/api/v1/ai", tags=["AI Services"])


# Request/Response Models

class CPTPredictionRequest(BaseModel):
    session_id: str
    duration_minutes: int
    interventions_used: List[str] = []
    has_mse: bool = False
    has_risk_assessment: bool = False
    audio_transcript: Optional[str] = None
    subjective_report: Optional[str] = None
    content_of_therapy: Optional[str] = None
    progress_toward_goals: Optional[str] = None
    patient_age: Optional[int] = None


class CPTFeedbackRequest(BaseModel):
    prediction_id: int
    final_cpt_code: str
    was_accepted: bool
    override_reason: Optional[str] = None


class ComplianceCheckRequest(BaseModel):
    cpt_code: str
    patient_state: str
    payer_name: Optional[str] = None
    is_telehealth: bool = False
    has_90785: bool = False  # Interactive complexity
    duration_minutes: Optional[int] = None


class DiagnosisPredictionRequest(BaseModel):
    session_id: str
    subjective_report: Optional[str] = None
    audio_transcript: Optional[str] = None
    clinical_summary: Optional[str] = None
    standardized_assessments: List[Dict[str, Any]] = []


class DenialRiskRequest(BaseModel):
    cpt_code: str
    payer_name: str
    has_preauth: bool
    diagnosis_codes: List[str] = []


class FeatureConfigUpdate(BaseModel):
    speech_to_text_enabled: Optional[bool] = None
    cpt_prediction_enabled: Optional[bool] = None
    rules_engine_enabled: Optional[bool] = None
    denial_prediction_enabled: Optional[bool] = None
    appeals_generation_enabled: Optional[bool] = None
    authorization_tracking_enabled: Optional[bool] = None


class GenerateRuleRequest(BaseModel):
    rule_type: str  # "state" or "payer"
    entity_name: str  # State code (TX, CA) or Payer name
    custom_prompt: Optional[str] = None


# CPT Prediction Endpoints

@router.post("/cpt/predict")
async def predict_cpt_codes(
    request: CPTPredictionRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context)
):
    """
    Predict CPT codes based on clinical documentation
    """
    clinic_id = auth_context.clinic_id
    user_id = auth_context.user_id
    
    # Check if feature is enabled
    ai_mgmt = AIManagementService(db)
    if not ai_mgmt.is_feature_enabled(clinic_id, "cpt_prediction"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="CPT prediction feature is disabled for this clinic"
        )
    
    # Build composite clinical note
    clinical_note = CompositeClinicalNote(
        session_id=request.session_id,
        session_start=datetime.utcnow(),  # Will be replaced with actual
        session_end=datetime.utcnow(),
        duration_minutes=request.duration_minutes,
        audio_transcript=request.audio_transcript,
        interventions_used=request.interventions_used,
        subjective_report=request.subjective_report,
        content_of_therapy=request.content_of_therapy,
        progress_toward_goals=request.progress_toward_goals,
        created_by=user_id,
        clinic_id=clinic_id,
        patient_id="anonymous"  # Privacy-preserving
    )
    
    # Get prediction
    service = CPTPredictionService()
    result = service.predict_cpt_codes(
        clinical_note=clinical_note,
        user_id=user_id,
        clinic_id=clinic_id
    )
    
    # Track usage
    ai_mgmt.track_usage(
        clinic_id=clinic_id,
        service_name="cpt_prediction",
        operation="predict",
        user_id=user_id,
        input_tokens=len(request.audio_transcript or "") // 4,  # Rough estimate
        success=result.get("success", False),
        processing_time_ms=result.get("processing_time_ms"),
        metadata={"session_id": request.session_id}
    )
    
    # Save prediction for feedback loop
    if result.get("success"):
        prediction_record = ai_mgmt.save_cpt_prediction(
            clinic_id=clinic_id,
            session_id=request.session_id,
            user_id=user_id,
            duration_minutes=request.duration_minutes,
            predicted_cpt_codes=result.get("predictions", []),
            prediction_confidence=result.get("predictions", [{}])[0].get("confidence") if result.get("predictions") else None,
            patient_age=request.patient_age
        )
        result["prediction_id"] = prediction_record.id
    
    return result


@router.post("/cpt/feedback")
async def record_cpt_feedback(
    request: CPTFeedbackRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context)
):
    """
    Record user's final CPT code selection for model improvement
    """
    clinic_id = auth_context.clinic_id
    
    ai_mgmt = AIManagementService(db)
    result = ai_mgmt.record_cpt_selection(
        prediction_id=request.prediction_id,
        final_cpt_code=request.final_cpt_code,
        was_accepted=request.was_accepted,
        override_reason=request.override_reason
    )
    
    return {
        "success": True,
        "message": "Feedback recorded successfully",
        "prediction_id": result.id
    }


# Diagnosis Prediction Endpoints

@router.post("/diagnosis/predict")
async def predict_diagnosis_codes(
    request: DiagnosisPredictionRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context)
):
    """
    Predict ICD-10 and DSM-5 codes from clinical documentation
    """
    clinic_id = auth_context.clinic_id
    user_id = auth_context.user_id

    # Get clinic's state from Organization for state-specific code filtering
    from app.models.organization import Organization

    clinic_state = None
    org = db.query(Organization).filter(Organization.clinic_id == clinic_id).first()
    if org and org.address_state:
        clinic_state = org.address_state

    # Build composite clinical note
    from app.models.questionnaire import StandardizedAssessmentResult

    clinical_note = CompositeClinicalNote(
        session_id=request.session_id,
        session_start=datetime.utcnow(),
        session_end=datetime.utcnow(),
        duration_minutes=0,  # Not needed for diagnosis
        subjective_report=request.subjective_report,
        audio_transcript=request.audio_transcript,
        clinical_summary=request.clinical_summary,
        standardized_assessments=[
            StandardizedAssessmentResult(**assessment)
            for assessment in request.standardized_assessments
        ] if request.standardized_assessments else [],
        created_by=user_id,
        clinic_id=clinic_id,
        patient_id="anonymous"
    )

    # Get prediction with database access for state-specific codes
    service = DiagnosisPredictionService(db=db)
    result = service.predict_diagnosis_codes(
        clinical_note=clinical_note,
        user_id=user_id,
        clinic_id=clinic_id,
        state=clinic_state,
    )

    # Track usage
    ai_mgmt = AIManagementService(db)
    ai_mgmt.track_usage(
        clinic_id=clinic_id,
        service_name="diagnosis_prediction",
        operation="predict",
        user_id=user_id,
        input_tokens=len(request.subjective_report or "") // 4,
        success=result.get("success", False),
        processing_time_ms=result.get("processing_time_ms"),
        metadata={"session_id": request.session_id}
    )

    return result


@router.get("/diagnosis/supported")
async def get_supported_diagnoses(
    auth_context: AuthContext = Depends(get_current_auth_context)
):
    """
    Get list of all supported diagnosis codes
    """
    service = DiagnosisPredictionService()
    diagnoses = service.get_supported_diagnoses()
    
    return {
        "success": True,
        "count": len(diagnoses),
        "diagnoses": diagnoses
    }


# Rules Engine Endpoints

@router.post("/rules/check-compliance")
async def check_compliance(
    request: ComplianceCheckRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context)
):
    """
    Check billing compliance and get recommendations
    """
    clinic_id = auth_context.clinic_id
    user_id = auth_context.user_id

    # Check if feature is enabled
    ai_mgmt = AIManagementService(db)
    if not ai_mgmt.is_feature_enabled(clinic_id, "rules_engine"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Rules engine feature is disabled for this clinic"
        )

    service = RulesEngineService()
    result = service.check_compliance(
        cpt_code=request.cpt_code,
        patient_state=request.patient_state,
        payer_name=request.payer_name,
        is_telehealth=request.is_telehealth,
        user_id=user_id,
        clinic_id=clinic_id,
        additional_context={
            "has_90785": request.has_90785,
            "duration_minutes": request.duration_minutes,
        },
        db=db,
    )

    # Track usage
    ai_mgmt.track_usage(
        clinic_id=clinic_id,
        service_name="rules_engine",
        operation="check_compliance",
        user_id=user_id,
        success=result.get("success", False),
        processing_time_ms=result.get("processing_time_ms"),
        metadata={"cpt_code": request.cpt_code}
    )

    return result


# Denial Prediction Endpoints (Minimal)

@router.post("/denial/predict-risk")
async def predict_denial_risk(
    request: DenialRiskRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context)
):
    """
    Predict denial risk for a claim
    """
    clinic_id = auth_context.clinic_id
    user_id = auth_context.user_id
    
    # Check if feature is enabled
    ai_mgmt = AIManagementService(db)
    if not ai_mgmt.is_feature_enabled(clinic_id, "denial_prediction"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Denial prediction feature is disabled for this clinic"
        )
    
    service = DenialPredictionService()
    result = service.predict_denial_risk(
        cpt_code=request.cpt_code,
        payer_name=request.payer_name,
        has_preauth=request.has_preauth,
        diagnosis_codes=request.diagnosis_codes,
        user_id=user_id,
        clinic_id=clinic_id
    )
    
    # Track usage
    ai_mgmt.track_usage(
        clinic_id=clinic_id,
        service_name="denial_prediction",
        operation="predict_risk",
        user_id=user_id,
        success=result.get("success", False)
    )
    
    return result


# AI Management Endpoints

@router.get("/config")
async def get_ai_config(
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context)
):
    """
    Get AI feature configuration for current clinic
    """
    clinic_id = auth_context.clinic_id
    
    ai_mgmt = AIManagementService(db)
    config = ai_mgmt.get_ai_config(clinic_id)
    
    return config.to_dict()


@router.put("/config")
async def update_ai_config(
    updates: FeatureConfigUpdate,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context)
):
    """
    Update AI feature configuration (Admin only)
    """
    clinic_id = auth_context.clinic_id
    user_id = auth_context.user_id
    
    # Check if user is admin
    if auth_context.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can modify AI configuration"
        )
    
    ai_mgmt = AIManagementService(db)
    config = ai_mgmt.update_ai_config(
        clinic_id=clinic_id,
        updates=updates.model_dump(exclude_none=True),
        updated_by=user_id
    )
    
    return {
        "success": True,
        "message": "AI configuration updated successfully",
        "config": config.to_dict()
    }


@router.get("/usage/summary")
async def get_usage_summary(
    days: int = 30,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context)
):
    """
    Get AI usage summary for current clinic
    """
    clinic_id = auth_context.clinic_id
    
    ai_mgmt = AIManagementService(db)
    summary = ai_mgmt.get_usage_summary(clinic_id, days=days)
    
    return summary


@router.get("/usage/detailed")
async def get_detailed_usage(
    service_name: Optional[str] = None,
    days: int = 7,
    limit: int = 100,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context)
):
    """
    Get detailed AI usage records
    """
    clinic_id = auth_context.clinic_id
    
    ai_mgmt = AIManagementService(db)
    records = ai_mgmt.get_detailed_usage(
        clinic_id=clinic_id,
        service_name=service_name,
        days=days,
        limit=limit
    )
    
    return {
        "records": records,
        "total": len(records)
    }


@router.get("/cpt/stats")
async def get_cpt_prediction_stats(
    days: int = 30,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context)
):
    """
    Get CPT prediction accuracy statistics
    """
    clinic_id = auth_context.clinic_id

    ai_mgmt = AIManagementService(db)
    stats = ai_mgmt.get_cpt_prediction_stats(clinic_id, days=days)

    return stats


# Billing Rules Management Endpoints


@router.post("/rules/generate")
async def generate_billing_rule(
    request: GenerateRuleRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """
    Generate a new billing rule using Vertex AI
    Admin only
    """
    if auth_context.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can generate billing rules",
        )

    clinic_id = auth_context.clinic_id
    user_id = auth_context.user_id

    # Generate rule using Vertex AI
    generator = RuleGeneratorService()

    if request.rule_type.lower() == "state":
        result = generator.generate_state_telehealth_rules(
            state_code=request.entity_name.upper(),
            custom_prompt=request.custom_prompt,
            user_id=user_id,
            clinic_id=clinic_id,
        )
        rule_type = RuleType.STATE_TELEHEALTH
    elif request.rule_type.lower() == "payer":
        result = generator.generate_payer_rules(
            payer_name=request.entity_name,
            custom_prompt=request.custom_prompt,
            user_id=user_id,
            clinic_id=clinic_id,
        )
        rule_type = RuleType.PAYER_SPECIFIC
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="rule_type must be 'state' or 'payer'",
        )

    if not result.get("success"):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=result.get("error", "Failed to generate rule"),
        )

    # Save to database
    rule_data = result["rule_data"]

    # Check if rule already exists
    existing_rule = (
        db.query(BillingRule)
        .filter(
            BillingRule.rule_type == rule_type,
            BillingRule.entity_name == request.entity_name.upper(),
        )
        .first()
    )

    if existing_rule:
        # Update existing rule
        existing_rule.status = RuleStatus.ACTIVE
        existing_rule.custom_prompt = request.custom_prompt
        existing_rule.ai_generated_content = result
        existing_rule.updated_by = user_id

        if rule_type == RuleType.STATE_TELEHEALTH:
            existing_rule.modifier = rule_data.get("modifier")
            existing_rule.pos_code = rule_data.get("pos_code")
            existing_rule.requirements = rule_data.get("requirements")
            existing_rule.source = rule_data.get("source")
        else:
            existing_rule.preauth_required = rule_data.get("preauth_required")
            existing_rule.documentation_requirements = rule_data.get(
                "documentation_requirements"
            )
            existing_rule.modifiers_config = rule_data.get("modifiers")
            existing_rule.source = rule_data.get("source")

        db.commit()
        db.refresh(existing_rule)

        return {
            "success": True,
            "message": "Billing rule updated successfully",
            "rule": existing_rule.to_dict(),
            "ai_response": result,
        }
    else:
        # Create new rule
        new_rule = BillingRule(
            id=str(uuid.uuid4()),
            rule_type=rule_type,
            entity_name=request.entity_name.upper(),
            custom_prompt=request.custom_prompt,
            ai_generated_content=result,
            created_by=user_id,
            status=RuleStatus.ACTIVE,
        )

        if rule_type == RuleType.STATE_TELEHEALTH:
            new_rule.modifier = rule_data.get("modifier")
            new_rule.pos_code = rule_data.get("pos_code")
            new_rule.requirements = rule_data.get("requirements")
            new_rule.source = rule_data.get("source")
        else:
            new_rule.preauth_required = rule_data.get("preauth_required")
            new_rule.documentation_requirements = rule_data.get(
                "documentation_requirements"
            )
            new_rule.modifiers_config = rule_data.get("modifiers")
            new_rule.source = rule_data.get("source")

        db.add(new_rule)
        db.commit()
        db.refresh(new_rule)

        return {
            "success": True,
            "message": "Billing rule created successfully",
            "rule": new_rule.to_dict(),
            "ai_response": result,
        }


@router.get("/rules/all")
async def get_all_billing_rules(
    rule_type: Optional[str] = None,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """
    Get all billing rules
    Admin only
    """
    if auth_context.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can view billing rules",
        )

    query = db.query(BillingRule).filter(BillingRule.status == RuleStatus.ACTIVE)

    if rule_type:
        if rule_type.lower() == "state":
            query = query.filter(BillingRule.rule_type == RuleType.STATE_TELEHEALTH)
        elif rule_type.lower() == "payer":
            query = query.filter(BillingRule.rule_type == RuleType.PAYER_SPECIFIC)

    rules = query.all()

    return {
        "success": True,
        "count": len(rules),
        "rules": [rule.to_dict() for rule in rules],
    }


@router.delete("/rules/{rule_id}")
async def delete_billing_rule(
    rule_id: str,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """
    Delete (deactivate) a billing rule
    Admin only
    """
    if auth_context.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can delete billing rules",
        )

    rule = db.query(BillingRule).filter(BillingRule.id == rule_id).first()

    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Billing rule not found"
        )

    # Soft delete by setting status to inactive
    rule.status = RuleStatus.INACTIVE
    rule.updated_by = auth_context.user_id
    db.commit()

    return {"success": True, "message": "Billing rule deactivated successfully"}


@router.post("/medical-codes/fetch-updates")
async def fetch_medical_code_updates(
    store_codes: bool = True,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
):
    """
    Fetch latest DSM-5 and ICD-10-CM code updates
    Checks for new codes, deprecated codes, and changes
    Admin only

    Args:
        store_codes: If True, automatically stores fetched codes in the database
    """
    if auth_context.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can fetch medical code updates",
        )

    from app.services.ai.medical_code_update_service import MedicalCodeUpdateService
    from app.models.organization import Organization

    try:
        # Get clinic's state from Organization
        clinic_state = None
        org = (
            db.query(Organization)
            .filter(Organization.clinic_id == auth_context.clinic_id)
            .first()
        )

        if org and org.address_state:
            clinic_state = org.address_state

        # Fetch code updates
        service = MedicalCodeUpdateService()
        result = service.fetch_code_updates(
            clinic_id=auth_context.clinic_id,
            user_id=auth_context.user_id,
            state=clinic_state,
        )

        # Store codes if requested
        storage_counts = {}
        if store_codes:
            storage_counts = service.store_code_updates(
                db=db, clinic_id=auth_context.clinic_id, code_updates=result
            )

        return {
            "success": True,
            "state": clinic_state,
            "new_codes": result.get("new_codes", []),
            "deprecated_codes": result.get("deprecated_codes", []),
            "changed_codes": result.get("changed_codes", []),
            "summary": result.get("summary", ""),
            "processing_time_ms": result.get("processing_time_ms", 0),
            "last_check_date": datetime.utcnow().isoformat(),
            "stored": store_codes,
            "storage_counts": storage_counts if store_codes else None,
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch medical code updates: {str(e)}",
        )
