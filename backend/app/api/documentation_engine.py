"""
Documentation Engine API
Endpoints for audio transcription and clinical note composition
"""
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from typing import Dict, Any, List, Optional
from datetime import datetime
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.services.ai.speech_to_text_service import SpeechToTextService
from app.services.clinical_note_composer import ClinicalNoteComposer
from app.services.ai_management_service import AIManagementService
from app.models.questionnaire import (
    CompositeClinicalNote,
    MentalStatusExamination,
    RiskAssessment,
    StandardizedAssessmentResult
)
from app.core.auth_core.auth_middleware import (
    get_current_auth_context,
    get_db_for_auth_context,
    AuthContext,
)

router = APIRouter(prefix="/api/v1/documentation", tags=["documentation-engine"])


# Request/Response Models

class TranscribeRequest(BaseModel):
    """Request model for audio transcription"""
    session_id: str
    clinic_id: str
    enable_punctuation: bool = True
    language_code: str = "en-US"


class TranscribeResponse(BaseModel):
    """Response model for transcription"""
    success: bool
    transcript: str
    confidence: float
    word_count: int
    session_id: str


class ComposeNoteRequest(BaseModel):
    """Request model for composing clinical note"""
    session_id: str
    session_start: datetime
    session_end: datetime
    patient_id: str
    audio_transcript: Optional[str] = None
    mental_status_exam: Optional[Dict[str, Any]] = None
    risk_assessment: Optional[Dict[str, Any]] = None
    standardized_assessments: Optional[List[Dict[str, Any]]] = None
    subjective_report: Optional[str] = None
    interventions_used: Optional[List[str]] = None
    content_of_therapy: Optional[str] = None
    progress_toward_goals: Optional[str] = None
    clinical_summary: Optional[str] = None


class ComposeNoteResponse(BaseModel):
    """Response model for composed note"""
    success: bool
    composite_note: Dict[str, Any]
    validation: Dict[str, Any]
    ai_features: Dict[str, Any]


# Endpoints


@router.post("/transcribe", response_model=TranscribeResponse)
async def transcribe_audio(
    audio_file: UploadFile = File(...),
    session_id: str = None,
    auth_context: AuthContext = Depends(get_current_auth_context),
    db: Session = Depends(get_db_for_auth_context),
) -> TranscribeResponse:
    """
    Transcribe audio to text using medical dictation model
    
    Security:
    - Audio content NOT stored (per HIPAA requirements)
    - Only transcript is returned
    - All access logged
    """
    try:
        # Check if feature is enabled
        ai_mgmt = AIManagementService(db)
        if not ai_mgmt.is_feature_enabled(auth_context.clinic_id, "speech_to_text"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Speech-to-text feature is disabled for this clinic",
            )

        # Read audio content
        audio_content = await audio_file.read()

        # Transcribe
        service = SpeechToTextService()
        result = service.transcribe_audio(
            audio_content=audio_content,
            user_id=auth_context.user_id,
            clinic_id=auth_context.clinic_id,
            session_id=session_id,
        )

        if not result.get("success"):
            raise HTTPException(
                status_code=500,
                detail=result.get("message", "Transcription failed")
            )

        # Track usage in AI management
        ai_mgmt.track_usage(
            clinic_id=auth_context.clinic_id,
            service_name="speech_to_text",
            operation="transcribe",
            user_id=auth_context.user_id,
            input_tokens=0,  # Audio doesn't have tokens
            output_tokens=result.get("word_count", 0),
            success=True,
            processing_time_ms=result.get("processing_time_ms"),
            metadata={
                "session_id": session_id,
                "word_count": result.get("word_count", 0),
                "confidence": result.get("confidence", 0.0),
            },
        )

        return TranscribeResponse(
            success=True,
            transcript=result["transcript"],
            confidence=result["confidence"],
            word_count=result["word_count"],
            session_id=session_id or "unknown"
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing audio: {str(e)}"
        )


@router.post("/compose-note", response_model=ComposeNoteResponse)
async def compose_clinical_note(
    request: ComposeNoteRequest,
    auth_context: AuthContext = Depends(get_current_auth_context),
) -> ComposeNoteResponse:
    """
    Compose a complete clinical note from structured + unstructured data
    
    Creates the Composite Clinical Note per AI-Tech Spec
    """
    try:
        composer = ClinicalNoteComposer()

        # Parse structured components if provided
        mse = None
        if request.mental_status_exam:
            mse = MentalStatusExamination(**request.mental_status_exam)

        risk = None
        if request.risk_assessment:
            risk = RiskAssessment(**request.risk_assessment)

        assessments = []
        if request.standardized_assessments:
            assessments = [
                StandardizedAssessmentResult(**a) 
                for a in request.standardized_assessments
            ]

        # Compose the note
        composite_note = composer.compose_note(
            session_id=request.session_id,
            session_start=request.session_start,
            session_end=request.session_end,
            created_by=auth_context.user_id,
            clinic_id=auth_context.clinic_id,
            patient_id=request.patient_id,
            audio_transcript=request.audio_transcript,
            mental_status_exam=mse,
            risk_assessment=risk,
            standardized_assessments=assessments,
            subjective_report=request.subjective_report,
            interventions_used=request.interventions_used,
            content_of_therapy=request.content_of_therapy,
            progress_toward_goals=request.progress_toward_goals,
            clinical_summary=request.clinical_summary,
        )

        # Validate completeness
        validation = composer.validate_note_completeness(composite_note)

        # Extract features for AI
        ai_features = composer.extract_features_for_ai(composite_note)

        return ComposeNoteResponse(
            success=True,
            composite_note=composite_note.to_dict(),
            validation=validation,
            ai_features=ai_features
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error composing note: {str(e)}"
        )


@router.get("/session/{session_id}/features")
async def get_ai_features(
    session_id: str, auth_context: AuthContext = Depends(get_current_auth_context)
) -> Dict[str, Any]:
    """
    Get AI-ready features from an existing session's composite note
    
    This endpoint would fetch a stored composite note and extract features
    for AI model consumption (CPT coding, denial prediction, etc.)
    """
    # TODO: Implement after session storage is integrated
    raise HTTPException(
        status_code=501,
        detail="Feature extraction from stored sessions - coming soon"
    )


@router.post("/validate-note")
async def validate_clinical_note(
    composite_note: Dict[str, Any],
    auth_context: AuthContext = Depends(get_current_auth_context),
) -> Dict[str, Any]:
    """
    Validate a clinical note for completeness and compliance
    
    Args:
        composite_note: Composite clinical note as dictionary
        
    Returns:
        Validation result with issues and warnings
    """
    try:
        note = CompositeClinicalNote(**composite_note)
        composer = ClinicalNoteComposer()
        validation = composer.validate_note_completeness(note)

        return validation

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid note structure: {str(e)}"
        )
