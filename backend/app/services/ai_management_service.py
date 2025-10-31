"""
AI Management Service
Handles AI feature configuration and usage tracking
HIPAA Compliance: Uses Safe Harbor de-identification for training data
"""
from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, timedelta
from app.models.ai_management import (
    AIServiceConfig,
    AIUsageTracking,
    CPTPredictionResult,
    DenialPrediction
)
from app.services.ai.ai_data_handler import AIDataHandler
from app.core.logging_core import Logger, LogAction


class AIManagementService:
    """
    Service for managing AI features and tracking usage
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.data_handler = AIDataHandler()
    
    # Feature Configuration Management
    
    def get_ai_config(self, clinic_id: str) -> Optional[AIServiceConfig]:
        """Get AI configuration for a clinic"""
        config = self.db.query(AIServiceConfig).filter(
            AIServiceConfig.clinic_id == clinic_id
        ).first()
        
        if not config:
            # Create default config
            config = self._create_default_config(clinic_id)
        
        return config
    
    def _create_default_config(self, clinic_id: str) -> AIServiceConfig:
        """Create default AI configuration (all features enabled)"""
        config = AIServiceConfig(
            clinic_id=clinic_id,
            speech_to_text_enabled=True,
            cpt_prediction_enabled=True,
            rules_engine_enabled=True,
            denial_prediction_enabled=True,
            appeals_generation_enabled=True,
            authorization_tracking_enabled=True,
            config_json={}
        )
        self.db.add(config)
        self.db.commit()
        self.db.refresh(config)
        return config
    
    def update_ai_config(
        self,
        clinic_id: str,
        updates: Dict[str, Any],
        updated_by: str
    ) -> AIServiceConfig:
        """Update AI configuration for a clinic"""
        config = self.get_ai_config(clinic_id)
        
        # Update feature toggles
        for key, value in updates.items():
            if hasattr(config, key):
                setattr(config, key, value)
        
        config.updated_by = updated_by
        config.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(config)
        return config
    
    def is_feature_enabled(self, clinic_id: str, feature_name: str) -> bool:
        """Check if a specific AI feature is enabled"""
        config = self.get_ai_config(clinic_id)
        feature_key = f"{feature_name}_enabled"
        return getattr(config, feature_key, False)
    
    # Usage Tracking
    
    def track_usage(
        self,
        clinic_id: str,
        service_name: str,
        operation: str,
        user_id: Optional[str] = None,
        input_tokens: int = 0,
        output_tokens: int = 0,
        audio_duration_seconds: float = 0.0,
        processing_time_ms: Optional[int] = None,
        success: bool = True,
        error_message: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> AIUsageTracking:
        """Track AI service usage"""
        usage = AIUsageTracking(
            clinic_id=clinic_id,
            user_id=user_id,
            service_name=service_name,
            operation=operation,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            audio_duration_seconds=audio_duration_seconds,
            processing_time_ms=processing_time_ms,
            success=success,
            error_message=error_message,
            metadata_json=metadata or {}
        )
        self.db.add(usage)
        self.db.commit()
        return usage
    
    def get_usage_summary(
        self,
        clinic_id: str,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get usage summary for a clinic"""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Query usage records
        usage_records = self.db.query(AIUsageTracking).filter(
            and_(
                AIUsageTracking.clinic_id == clinic_id,
                AIUsageTracking.created_at >= start_date
            )
        ).all()
        
        # Aggregate by service
        summary_by_service = {}
        total_calls = len(usage_records)
        total_errors = 0
        
        for record in usage_records:
            service = record.service_name
            if service not in summary_by_service:
                summary_by_service[service] = {
                    "service_name": service,
                    "total_calls": 0,
                    "successful_calls": 0,
                    "failed_calls": 0,
                    "total_input_tokens": 0,
                    "total_output_tokens": 0,
                    "total_audio_minutes": 0.0,
                    "avg_processing_time_ms": 0
                }
            
            svc = summary_by_service[service]
            svc["total_calls"] += 1
            
            if record.success:
                svc["successful_calls"] += 1
            else:
                svc["failed_calls"] += 1
                total_errors += 1
            
            svc["total_input_tokens"] += record.input_tokens or 0
            svc["total_output_tokens"] += record.output_tokens or 0
            svc["total_audio_minutes"] += (record.audio_duration_seconds or 0) / 60.0
        
        # Calculate averages
        for service, data in summary_by_service.items():
            processing_times = [
                r.processing_time_ms for r in usage_records
                if r.service_name == service and r.processing_time_ms
            ]
            if processing_times:
                data["avg_processing_time_ms"] = int(sum(processing_times) / len(processing_times))
        
        return {
            "clinic_id": clinic_id,
            "period_days": days,
            "total_api_calls": total_calls,
            "total_errors": total_errors,
            "success_rate": round((total_calls - total_errors) / total_calls * 100, 1) if total_calls > 0 else 0,
            "services": list(summary_by_service.values())
        }
    
    def get_detailed_usage(
        self,
        clinic_id: str,
        service_name: Optional[str] = None,
        days: int = 7,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get detailed usage records"""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        query = self.db.query(AIUsageTracking).filter(
            and_(
                AIUsageTracking.clinic_id == clinic_id,
                AIUsageTracking.created_at >= start_date
            )
        )
        
        if service_name:
            query = query.filter(AIUsageTracking.service_name == service_name)
        
        records = query.order_by(AIUsageTracking.created_at.desc()).limit(limit).all()
        
        return [record.to_dict() for record in records]
    
    # CPT Prediction Management
    
    def save_cpt_prediction(
        self,
        clinic_id: str,
        session_id: str,
        user_id: str,
        duration_minutes: int,
        predicted_cpt_codes: List[Dict[str, Any]],
        prediction_confidence: Optional[float] = None,
        patient_age: Optional[int] = None,
        model_version: str = "v1.0"
    ) -> CPTPredictionResult:
        """
        Save CPT prediction for feedback loop
        Note: Stores anonymized metadata per HIPAA Safe Harbor
        Ages >89 are generalized to 90+
        """
        # Anonymize patient age per HIPAA Safe Harbor (ages >89 become 90)
        anonymized_metadata = self.data_handler.anonymize_prediction_metadata(
            session_id=session_id,
            patient_age=patient_age
        )
        
        # Log that we're storing training data in de-identified form
        Logger.log(
            action=LogAction.AI_REQUEST,
            user_id=user_id,
            clinic_id=clinic_id,
            details={
                "operation": "save_cpt_prediction",
                "purpose": "feedback_loop_training_data",
                "age_generalized": patient_age != anonymized_metadata.get("patient_age_generalized"),
                "hipaa_compliant": True
            }
        )
        
        prediction = CPTPredictionResult(
            clinic_id=clinic_id,
            session_id=session_id,
            user_id=user_id,
            duration_minutes=duration_minutes,
            patient_age=anonymized_metadata.get("patient_age_generalized"),  # Anonymized
            predicted_cpt_codes=predicted_cpt_codes,
            prediction_confidence=prediction_confidence,
            model_version=model_version
        )
        self.db.add(prediction)
        self.db.commit()
        self.db.refresh(prediction)
        return prediction
    
    def record_cpt_selection(
        self,
        prediction_id: int,
        final_cpt_code: str,
        was_accepted: bool,
        override_reason: Optional[str] = None
    ) -> CPTPredictionResult:
        """Record user's final CPT code selection"""
        prediction = self.db.query(CPTPredictionResult).filter(
            CPTPredictionResult.id == prediction_id
        ).first()
        
        if prediction:
            prediction.final_cpt_code = final_cpt_code
            prediction.was_prediction_accepted = was_accepted
            prediction.override_reason = override_reason
            prediction.finalized_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(prediction)
        
        return prediction
    
    def get_cpt_prediction_stats(self, clinic_id: str, days: int = 30) -> Dict[str, Any]:
        """Get CPT prediction accuracy statistics"""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        predictions = self.db.query(CPTPredictionResult).filter(
            and_(
                CPTPredictionResult.clinic_id == clinic_id,
                CPTPredictionResult.predicted_at >= start_date,
                CPTPredictionResult.was_prediction_accepted.isnot(None)
            )
        ).all()
        
        total = len(predictions)
        if total == 0:
            return {
                "total_predictions": 0,
                "acceptance_rate": 0,
                "common_overrides": []
            }
        
        accepted = sum(1 for p in predictions if p.was_prediction_accepted)
        
        # Count override reasons
        override_counts = {}
        for p in predictions:
            if not p.was_prediction_accepted and p.override_reason:
                override_counts[p.override_reason] = override_counts.get(p.override_reason, 0) + 1
        
        common_overrides = [
            {"reason": reason, "count": count}
            for reason, count in sorted(override_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        ]
        
        return {
            "total_predictions": total,
            "accepted_predictions": accepted,
            "acceptance_rate": round(accepted / total * 100, 1),
            "common_overrides": common_overrides
        }
    
    # Denial Prediction Management (Minimal)
    
    def save_denial_prediction(
        self,
        clinic_id: str,
        session_id: str,
        denial_probability: float,
        risk_level: str,
        top_risk_factors: List[Dict[str, Any]],
        claim_id: Optional[str] = None,
        recommended_actions: Optional[List[str]] = None
    ) -> DenialPrediction:
        """Save denial risk prediction"""
        prediction = DenialPrediction(
            clinic_id=clinic_id,
            claim_id=claim_id,
            session_id=session_id,
            denial_probability=denial_probability,
            risk_level=risk_level,
            top_risk_factors=top_risk_factors,
            recommended_actions=recommended_actions or []
        )
        self.db.add(prediction)
        self.db.commit()
        self.db.refresh(prediction)
        return prediction

