"""
CPT Code Prediction Service
AI-powered CPT code suggestion based on clinical documentation
Per AI-Tech Spec Section IV
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
from app.core.ai_core.vertex_client import VertexAIClient
from app.models.questionnaire import CompositeClinicalNote
from app.core.logging_core import Logger, LogAction
from app.services.ai.ai_data_handler import AIDataHandler
import time


class CPTPredictionService(VertexAIClient):
    """
    CPT code prediction using NLP and session metadata
    
    Features:
    - Duration-based code selection (90832, 90834, 90837, etc.)
    - Clinical complexity assessment
    - Interactive complexity detection (90785 add-on)
    - Evidence-based justifications
    """
    
    # CPT code definitions for psychotherapy
    CPT_CODES = {
        "90832": {
            "description": "Psychotherapy, 30 minutes",
            "duration_range": (16, 37),
            "base_code": True
        },
        "90834": {
            "description": "Psychotherapy, 45 minutes",
            "duration_range": (38, 52),
            "base_code": True
        },
        "90837": {
            "description": "Psychotherapy, 60 minutes",
            "duration_range": (53, 999),
            "base_code": True
        },
        "90785": {
            "description": "Interactive complexity add-on",
            "duration_range": None,
            "base_code": False,
            "keywords": [
                "family present", "caregiver involvement", "highly agitated",
                "maladaptive communication", "interpreter", "language barrier",
                "developmental disability", "severe personality disorder"
            ]
        },
        "90791": {
            "description": "Psychiatric diagnostic evaluation",
            "duration_range": (60, 999),
            "base_code": True,
            "keywords": ["initial evaluation", "intake", "diagnostic assessment"]
        },
        "90839": {
            "description": "Psychotherapy for crisis, first 60 minutes",
            "duration_range": (60, 999),
            "base_code": True,
            "keywords": ["crisis", "suicidal", "homicidal", "acute distress", "emergency"]
        }
    }
    
    def __init__(self):
        super().__init__()
        self.data_handler = AIDataHandler()
    
    def predict_cpt_codes(
        self,
        clinical_note: CompositeClinicalNote,
        user_id: str,
        clinic_id: str
    ) -> Dict[str, Any]:
        """
        Predict appropriate CPT codes based on clinical documentation
        
        Args:
            clinical_note: Composite clinical note with session data
            user_id: Provider ID
            clinic_id: Clinic ID
            
        Returns:
            Dictionary with predicted codes and justifications
        """
        start_time = time.time()
        
        try:
            # Log transient access to identified data (HIPAA compliance)
            # Per AI-Tech Spec Stage 4: Real-time inference uses identified data transiently
            self.data_handler.log_identified_data_access(
                service_name="cpt_prediction",
                operation="predict",
                session_id=clinical_note.session_id,
                user_id=user_id,
                clinic_id=clinic_id,
                purpose="real_time_cpt_prediction"
            )
            
            self._log_ai_request(
                service="cpt_prediction",
                operation="predict",
                user_id=user_id,
                clinic_id=clinic_id,
                metadata={"session_id": clinical_note.session_id}
            )
            
            # Extract features
            features = self._extract_features(clinical_note)
            
            # Predict base CPT code (duration-based)
            base_code = self._predict_base_code(features)
            
            # Check for add-on codes
            add_on_codes = self._detect_add_on_codes(features)
            
            # Generate justifications
            predictions = []
            
            if base_code:
                predictions.append({
                    "code": base_code["code"],
                    "description": base_code["description"],
                    "confidence": base_code["confidence"],
                    "justification": base_code["justification"],
                    "type": "base"
                })
            
            for add_on in add_on_codes:
                predictions.append({
                    "code": add_on["code"],
                    "description": add_on["description"],
                    "confidence": add_on["confidence"],
                    "justification": add_on["justification"],
                    "type": "add_on"
                })
            
            processing_time = int((time.time() - start_time) * 1000)
            
            result = {
                "success": True,
                "session_id": clinical_note.session_id,
                "predictions": predictions,
                "session_duration_minutes": features["duration_minutes"],
                "processing_time_ms": processing_time
            }
            
            self._log_ai_response(
                service="cpt_prediction",
                operation="predict",
                success=True,
                user_id=user_id,
                clinic_id=clinic_id,
                metadata={
                    "session_id": clinical_note.session_id,
                    "predictions_count": len(predictions),
                    "processing_time_ms": processing_time
                }
            )
            
            return result
            
        except Exception as e:
            return self._handle_vertex_error(
                error=e,
                operation="predict_cpt_codes",
                context={
                    "session_id": clinical_note.session_id,
                    "user_id": user_id,
                    "clinic_id": clinic_id
                }
            )
    
    def _extract_features(self, note: CompositeClinicalNote) -> Dict[str, Any]:
        """Extract ML features from clinical note"""
        features = {
            "duration_minutes": note.duration_minutes,
            "has_transcript": bool(note.audio_transcript),
            "has_mse": bool(note.mental_status_exam),
            "has_risk_assessment": bool(note.risk_assessment),
            "interventions": note.interventions_used,
            "interventions_count": len(note.interventions_used),
            "has_progress_note": bool(note.progress_toward_goals),
            "standardized_assessment_count": len(note.standardized_assessments),
        }
        
        # Build text corpus for NLP
        text_parts = []
        if note.subjective_report:
            text_parts.append(note.subjective_report)
        if note.audio_transcript:
            text_parts.append(note.audio_transcript)
        if note.content_of_therapy:
            text_parts.append(note.content_of_therapy)
        if note.progress_toward_goals:
            text_parts.append(note.progress_toward_goals)
        
        features["text_corpus"] = " ".join(text_parts).lower()
        
        # Extract risk indicators
        if note.risk_assessment:
            features["has_si_hi"] = (
                note.risk_assessment.suicidal_ideation_status != "Convincingly Denies" or
                note.risk_assessment.homicidal_ideation_status != "Convincingly Denies"
            )
            features["high_risk"] = (
                note.risk_assessment.si_overall_risk in ["High", "Imminent"] or
                note.risk_assessment.hi_overall_risk in ["High", "Imminent"]
            )
        else:
            features["has_si_hi"] = False
            features["high_risk"] = False
        
        return features
    
    def _predict_base_code(self, features: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Predict base CPT code based on duration"""
        duration = features["duration_minutes"]
        
        # Check for crisis intervention indicators
        if features.get("high_risk") and "crisis" in features.get("text_corpus", ""):
            return {
                "code": "90839",
                "description": self.CPT_CODES["90839"]["description"],
                "confidence": 0.85,
                "justification": f"Session duration: {duration} minutes. Crisis intervention indicated based on high risk assessment."
            }
        
        # Check for diagnostic evaluation keywords
        text = features.get("text_corpus", "")
        if any(keyword in text for keyword in self.CPT_CODES["90791"].get("keywords", [])):
            if duration >= 60:
                return {
                    "code": "90791",
                    "description": self.CPT_CODES["90791"]["description"],
                    "confidence": 0.80,
                    "justification": f"Session duration: {duration} minutes. Initial diagnostic evaluation indicated."
                }
        
        # Standard duration-based selection
        for code, details in self.CPT_CODES.items():
            if details.get("base_code") and details["duration_range"]:
                min_dur, max_dur = details["duration_range"]
                if min_dur <= duration <= max_dur:
                    # Calculate confidence based on how well duration fits
                    mid_point = (min_dur + max_dur) / 2
                    distance_from_mid = abs(duration - mid_point)
                    range_size = max_dur - min_dur
                    confidence = 1.0 - (distance_from_mid / range_size) * 0.3
                    confidence = max(0.7, min(1.0, confidence))
                    
                    return {
                        "code": code,
                        "description": details["description"],
                        "confidence": round(confidence, 2),
                        "justification": f"Session duration: {duration} minutes (range for {code}: {min_dur}-{max_dur} minutes)"
                    }
        
        # Fallback if no match
        return {
            "code": "90834",
            "description": self.CPT_CODES["90834"]["description"],
            "confidence": 0.60,
            "justification": f"Session duration: {duration} minutes. Standard therapy session assumed."
        }
    
    def _detect_add_on_codes(self, features: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect add-on codes like 90785 (interactive complexity)"""
        add_ons = []
        text = features.get("text_corpus", "")
        
        # Check for interactive complexity (90785)
        complexity_keywords = self.CPT_CODES["90785"]["keywords"]
        matches = [kw for kw in complexity_keywords if kw in text]
        
        if matches:
            confidence = min(0.95, 0.65 + (len(matches) * 0.1))
            add_ons.append({
                "code": "90785",
                "description": self.CPT_CODES["90785"]["description"],
                "confidence": round(confidence, 2),
                "justification": f"Interactive complexity indicated: {', '.join(matches[:3])}"
            })
        
        return add_ons
    
    def record_prediction_feedback(
        self,
        session_id: str,
        predicted_codes: List[str],
        final_code: str,
        was_accepted: bool,
        override_reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Record user's code selection for feedback loop
        This will be used to improve the model over time
        
        Args:
            session_id: Session ID
            predicted_codes: What AI predicted
            final_code: What user selected
            was_accepted: Did user accept AI suggestion
            override_reason: Why user overrode (optional)
            
        Returns:
            Confirmation dictionary
        """
        # In production, this would store to database for model retraining
        Logger.log(
            action=LogAction.AI_RESPONSE,
            details={
                "service": "cpt_prediction",
                "operation": "feedback",
                "session_id": session_id,
                "predicted_codes": predicted_codes,
                "final_code": final_code,
                "was_accepted": was_accepted,
                "override_reason": override_reason
            }
        )
        
        return {
            "success": True,
            "message": "Feedback recorded for model improvement"
        }

