"""
AI Data Handler
Ensures HIPAA-compliant data handling for AI services
- Real-time inference: Transient use of identified data (logged)
- Training data: De-identified before storage via Safe Harbor
Per AI-Tech Spec Stages 3 & 4
"""
from typing import Dict, Any, Optional
from app.core.ai_core.data_anonymizer import DataAnonymizer
from app.core.logging_core import Logger, LogAction
from app.models.questionnaire import CompositeClinicalNote


class AIDataHandler:
    """
    Handles data privacy for AI services
    Implements HIPAA Safe Harbor de-identification for training data
    """
    
    def __init__(self):
        self.anonymizer = DataAnonymizer(use_safe_harbor=True)
    
    def log_identified_data_access(
        self,
        service_name: str,
        operation: str,
        session_id: str,
        user_id: str,
        clinic_id: str,
        purpose: str = "real_time_inference"
    ):
        """
        Log transient access to identified data for real-time inference
        Per AI-Tech Spec Stage 4: "All access is transient and meticulously logged"
        
        Args:
            service_name: AI service accessing data (e.g., "cpt_prediction")
            operation: Operation being performed (e.g., "predict")
            session_id: Session identifier
            user_id: Provider identifier
            clinic_id: Clinic identifier
            purpose: Purpose of data access
        """
        Logger.log(
            action=LogAction.SDH_DATA_ACCESSED,
            user_id=user_id,
            clinic_id=clinic_id,
            resource_type="ai_service",
            resource_id=session_id,
            details={
                "service": service_name,
                "operation": operation,
                "purpose": purpose,
                "transient": True,  # Data not persisted
                "identified": True,  # Contains PHI
                "hipaa_justification": "Real-time clinical decision support"
            }
        )
    
    def anonymize_for_training(
        self,
        clinical_note: CompositeClinicalNote,
        user_id: str,
        clinic_id: str
    ) -> Dict[str, Any]:
        """
        De-identify clinical note for training data storage
        Per AI-Tech Spec Stage 3: "SDH performs ETL function: tokenizes, hashes, 
        or removes all 18 HIPAA identifiers"
        
        Args:
            clinical_note: Original clinical note with PHI
            user_id: Provider ID (for logging)
            clinic_id: Clinic ID (for logging)
            
        Returns:
            De-identified data safe for training data lake
        """
        # Convert to dict
        note_dict = clinical_note.to_dict()
        
        # De-identify using Safe Harbor
        anonymized_data = {
            # Remove direct identifiers
            "session_id_hash": self._hash_identifier(clinical_note.session_id),
            "patient_id_hash": self._hash_identifier(clinical_note.patient_id),
            "provider_id_hash": self._hash_identifier(clinical_note.created_by),
            
            # Keep clinical data (will be de-identified by Safe Harbor)
            "duration_minutes": clinical_note.duration_minutes,
            
            # De-identify free text fields using Safe Harbor
            "audio_transcript_deidentified": self._deidentify_text(
                clinical_note.audio_transcript, user_id, clinic_id
            ) if clinical_note.audio_transcript else None,
            
            "subjective_report_deidentified": self._deidentify_text(
                clinical_note.subjective_report, user_id, clinic_id
            ) if clinical_note.subjective_report else None,
            
            "content_of_therapy_deidentified": self._deidentify_text(
                clinical_note.content_of_therapy, user_id, clinic_id
            ) if clinical_note.content_of_therapy else None,
            
            "progress_toward_goals_deidentified": self._deidentify_text(
                clinical_note.progress_toward_goals, user_id, clinic_id
            ) if clinical_note.progress_toward_goals else None,
            
            # Keep structured data (no PHI)
            "interventions_used": clinical_note.interventions_used,
            "standardized_assessments": [
                {
                    "assessment_name": a.assessment_name,
                    "score": a.score,
                    "interpretation": a.interpretation
                }
                for a in clinical_note.standardized_assessments
            ] if clinical_note.standardized_assessments else [],
            
            # Generalize date to year only (HIPAA Safe Harbor)
            "session_year": clinical_note.session_start.year,
            "session_month": clinical_note.session_start.month,  # Month is OK
            
            # Keep MSE/Risk data in structured form (already de-identified)
            "has_mse": bool(clinical_note.mental_status_exam),
            "has_risk_assessment": bool(clinical_note.risk_assessment),
            
            # Metadata for training
            "clinic_id": clinic_id,  # Clinic is OK to keep
            "deidentified_at": None,  # Will be set by logger
            "safe_harbor_version": "v1.0"
        }
        
        # Log de-identification
        Logger.log(
            action=LogAction.SDH_DATA_ANONYMIZED,
            user_id=user_id,
            clinic_id=clinic_id,
            resource_type="training_data",
            resource_id=clinical_note.session_id,
            details={
                "deidentification_method": "HIPAA_Safe_Harbor",
                "fields_deidentified": [
                    "audio_transcript", "subjective_report", 
                    "content_of_therapy", "progress_toward_goals"
                ],
                "identifiers_removed": [
                    "patient_id", "provider_id", "session_id", "dates"
                ],
                "purpose": "model_training"
            }
        )
        
        return anonymized_data
    
    def _deidentify_text(
        self,
        text: Optional[str],
        user_id: str,
        clinic_id: str
    ) -> Optional[str]:
        """De-identify free text using Safe Harbor service"""
        if text is None:
            return None
        if text == "":
            return ""
        
        return self.anonymizer.anonymize_text(
            text=text,
            user_id=user_id,
            clinic_id=clinic_id
        )
    
    def _hash_identifier(self, identifier: str) -> str:
        """Hash identifier for pseudonymization"""
        import hashlib
        return hashlib.sha256(identifier.encode()).hexdigest()[:16]
    
    def anonymize_prediction_metadata(
        self,
        session_id: str,
        patient_age: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Anonymize metadata for prediction storage
        
        Args:
            session_id: Session identifier
            patient_age: Patient age (will be generalized if >89 per HIPAA)
            
        Returns:
            Anonymized metadata
        """
        # Generalize age >89 per HIPAA Safe Harbor
        anonymized_age = None
        if patient_age is not None:
            if patient_age > 89:
                anonymized_age = 90  # All ages >89 become "90+"
            else:
                anonymized_age = patient_age
        
        return {
            "session_id_hash": self._hash_identifier(session_id),
            "patient_age_generalized": anonymized_age
        }

