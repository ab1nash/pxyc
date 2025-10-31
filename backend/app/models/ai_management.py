"""
AI Management Models
Track AI service usage, configuration, and feature toggles
"""
from sqlalchemy import Column, String, Integer, Boolean, Float, DateTime, JSON, Text
from sqlalchemy.sql import func
from app.database import Base
from datetime import datetime
from typing import Dict, Any


class AIServiceConfig(Base):
    """
    AI Service Configuration and Feature Toggles
    Controls which AI features are enabled per clinic
    """
    __tablename__ = "ai_service_config"
    
    id = Column(Integer, primary_key=True, index=True)
    clinic_id = Column(String, nullable=False, index=True)
    
    # Feature toggles (default all enabled)
    speech_to_text_enabled = Column(Boolean, default=True)
    cpt_prediction_enabled = Column(Boolean, default=True)
    rules_engine_enabled = Column(Boolean, default=True)
    denial_prediction_enabled = Column(Boolean, default=True)
    appeals_generation_enabled = Column(Boolean, default=True)
    authorization_tracking_enabled = Column(Boolean, default=True)
    
    # Service-specific settings
    config_json = Column(JSON, default={})
    
    # Audit fields
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    updated_by = Column(String, nullable=True)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "clinic_id": self.clinic_id,
            "speech_to_text_enabled": self.speech_to_text_enabled,
            "cpt_prediction_enabled": self.cpt_prediction_enabled,
            "rules_engine_enabled": self.rules_engine_enabled,
            "denial_prediction_enabled": self.denial_prediction_enabled,
            "appeals_generation_enabled": self.appeals_generation_enabled,
            "authorization_tracking_enabled": self.authorization_tracking_enabled,
            "config_json": self.config_json,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }


class AIUsageTracking(Base):
    """
    Track AI service usage for analytics and billing
    Records every AI service invocation
    """
    __tablename__ = "ai_usage_tracking"
    
    id = Column(Integer, primary_key=True, index=True)
    clinic_id = Column(String, nullable=False, index=True)
    user_id = Column(String, nullable=True, index=True)
    
    # Service identification
    service_name = Column(String, nullable=False, index=True)  # speech_to_text, cpt_prediction, etc.
    operation = Column(String, nullable=False)  # transcribe, predict, analyze, etc.
    
    # Usage metrics
    input_tokens = Column(Integer, default=0)  # For text-based services
    output_tokens = Column(Integer, default=0)
    audio_duration_seconds = Column(Float, default=0.0)  # For speech services
    processing_time_ms = Column(Integer, nullable=True)
    
    # Result tracking
    success = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)
    
    # Metadata
    metadata_json = Column(JSON, default={})  # session_id, patient_id (anonymized), etc.
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "clinic_id": self.clinic_id,
            "user_id": self.user_id,
            "service_name": self.service_name,
            "operation": self.operation,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "audio_duration_seconds": self.audio_duration_seconds,
            "processing_time_ms": self.processing_time_ms,
            "success": self.success,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "metadata": self.metadata_json
        }


class CPTPredictionResult(Base):
    """
    Store CPT code prediction results
    Enables feedback loop for model improvement
    """
    __tablename__ = "cpt_prediction_results"
    
    id = Column(Integer, primary_key=True, index=True)
    clinic_id = Column(String, nullable=False, index=True)
    session_id = Column(String, nullable=False, index=True)
    user_id = Column(String, nullable=False)
    
    # Session metadata
    duration_minutes = Column(Integer, nullable=False)
    patient_age = Column(Integer, nullable=True)
    
    # AI Predictions
    predicted_cpt_codes = Column(JSON, nullable=False)  # List of {code, confidence, justification}
    prediction_confidence = Column(Float, nullable=True)
    
    # Human decision (feedback loop)
    final_cpt_code = Column(String, nullable=True)  # What user actually selected
    was_prediction_accepted = Column(Boolean, nullable=True)
    override_reason = Column(String, nullable=True)
    
    # Model version tracking
    model_version = Column(String, default="v1.0")
    
    # Timestamps
    predicted_at = Column(DateTime(timezone=True), server_default=func.now())
    finalized_at = Column(DateTime(timezone=True), nullable=True)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "session_id": self.session_id,
            "duration_minutes": self.duration_minutes,
            "predicted_cpt_codes": self.predicted_cpt_codes,
            "prediction_confidence": self.prediction_confidence,
            "final_cpt_code": self.final_cpt_code,
            "was_prediction_accepted": self.was_prediction_accepted,
            "predicted_at": self.predicted_at.isoformat() if self.predicted_at else None
        }


class DenialPrediction(Base):
    """
    Store denial risk predictions
    """
    __tablename__ = "denial_predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    clinic_id = Column(String, nullable=False, index=True)
    claim_id = Column(String, nullable=True, index=True)  # If claim exists
    session_id = Column(String, nullable=False, index=True)
    
    # Prediction
    denial_probability = Column(Float, nullable=False)  # 0.0 to 1.0
    risk_level = Column(String, nullable=False)  # LOW, MODERATE, HIGH
    
    # Explanatory features (top factors)
    top_risk_factors = Column(JSON, nullable=False)  # [{feature, importance}]
    
    # Recommendations
    recommended_actions = Column(JSON, default=[])
    
    # Outcome tracking (feedback loop)
    actual_denial = Column(Boolean, nullable=True)
    denial_reason = Column(String, nullable=True)
    
    # Model version
    model_version = Column(String, default="v1.0")
    
    # Timestamps
    predicted_at = Column(DateTime(timezone=True), server_default=func.now())
    claim_submitted_at = Column(DateTime(timezone=True), nullable=True)
    outcome_recorded_at = Column(DateTime(timezone=True), nullable=True)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "session_id": self.session_id,
            "claim_id": self.claim_id,
            "denial_probability": self.denial_probability,
            "risk_level": self.risk_level,
            "top_risk_factors": self.top_risk_factors,
            "recommended_actions": self.recommended_actions,
            "predicted_at": self.predicted_at.isoformat() if self.predicted_at else None
        }

