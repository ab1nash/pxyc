"""
Clinical Note Composer Service
Combines audio transcript + structured questionnaires into Composite Clinical Note
Per AI-Tech Spec Section III.2
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
from app.models.questionnaire import (
    CompositeClinicalNote,
    MentalStatusExamination,
    RiskAssessment,
    StandardizedAssessmentResult
)
from app.core.logging_core import Logger, LogAction


class ClinicalNoteComposer:
    """
    Composes unified clinical notes from multiple data sources
    
    Combines:
    - Audio transcript (from Speech-to-Text)
    - Mental Status Exam (structured questionnaire)
    - Risk Assessment (structured)
    - Standardized assessments (PHQ-9, GAD-7, etc.)
    - Session metadata
    
    Outputs:
    - Composite Clinical Note (JSON object per AI-Tech Spec)
    """
    
    def compose_note(
        self,
        session_id: str,
        session_start: datetime,
        session_end: datetime,
        created_by: str,
        clinic_id: str,
        patient_id: str,
        audio_transcript: Optional[str] = None,
        mental_status_exam: Optional[MentalStatusExamination] = None,
        risk_assessment: Optional[RiskAssessment] = None,
        standardized_assessments: Optional[List[StandardizedAssessmentResult]] = None,
        subjective_report: Optional[str] = None,
        interventions_used: Optional[List[str]] = None,
        content_of_therapy: Optional[str] = None,
        progress_toward_goals: Optional[str] = None,
        clinical_summary: Optional[str] = None
    ) -> CompositeClinicalNote:
        """
        Compose a complete clinical note from all components
        
        Args:
            session_id: Unique session identifier
            session_start: Session start timestamp
            session_end: Session end timestamp
            created_by: Provider ID
            clinic_id: Clinic ID
            patient_id: Patient ID
            audio_transcript: Transcribed audio from session
            mental_status_exam: Structured MSE data
            risk_assessment: Risk assessment data
            standardized_assessments: List of assessment results (PHQ-9, etc.)
            subjective_report: Patient's subjective report
            interventions_used: List of therapeutic interventions
            content_of_therapy: Brief summary of session content
            progress_toward_goals: Assessment of goal progress
            clinical_summary: Clinician's summary/formulation
            
        Returns:
            CompositeClinicalNote object
        """
        # Calculate duration
        duration_minutes = int((session_end - session_start).total_seconds() / 60)
        
        # Create composite note
        composite_note = CompositeClinicalNote(
            session_id=session_id,
            session_start=session_start,
            session_end=session_end,
            duration_minutes=duration_minutes,
            audio_transcript=audio_transcript,
            mental_status_exam=mental_status_exam,
            risk_assessment=risk_assessment,
            standardized_assessments=standardized_assessments or [],
            subjective_report=subjective_report,
            interventions_used=interventions_used or [],
            content_of_therapy=content_of_therapy,
            progress_toward_goals=progress_toward_goals,
            clinical_summary=clinical_summary,
            created_by=created_by,
            clinic_id=clinic_id,
            patient_id=patient_id
        )
        
        # Log composite note creation
        Logger.log(
            action=LogAction.SESSION_CREATED,
            user_id=created_by,
            clinic_id=clinic_id,
            resource_type="composite_clinical_note",
            resource_id=session_id,
            details={
                "duration_minutes": duration_minutes,
                "has_audio_transcript": audio_transcript is not None,
                "has_mse": mental_status_exam is not None,
                "has_risk_assessment": risk_assessment is not None,
                "standardized_assessments_count": len(composite_note.standardized_assessments)
            }
        )
        
        return composite_note
    
    def extract_features_for_ai(
        self,
        composite_note: CompositeClinicalNote
    ) -> Dict[str, Any]:
        """
        Extract structured features from composite note for AI model input
        Per AI-Tech Spec Table 2: Feature Engineering
        
        Args:
            composite_note: Complete composite clinical note
            
        Returns:
            Dictionary of features ready for AI model consumption
        """
        features = {
            # Time-based features (critical for CPT coding)
            "session_duration_minutes": composite_note.duration_minutes,
            "session_date_year": composite_note.session_start.year,
            "session_date_month": composite_note.session_start.month,
            
            # Structured assessment scores (objective data)
            "phq9_score": None,
            "gad7_score": None,
            "has_suicide_screening": False,
            
            # Risk indicators (boolean flags)
            "has_suicidal_ideation": False,
            "si_risk_level": "low",
            "has_homicidal_ideation": False,
            
            # Intervention flags (derived from progress note)
            "interventions_count": len(composite_note.interventions_used),
            "uses_cbt": False,
            "uses_dbt": False,
            "uses_motivational_interviewing": False,
            
            # Complexity indicators (from MSE and risk)
            "has_psychotic_symptoms": False,
            "has_crisis_intervention": False,
            "interactive_complexity": False,
            
            # Text for NLP processing
            "clinical_text_for_nlp": ""
        }
        
        # Extract standardized assessment scores
        for assessment in composite_note.standardized_assessments:
            if assessment.assessment_name == "PHQ-9":
                features["phq9_score"] = assessment.score
            elif assessment.assessment_name == "GAD-7":
                features["gad7_score"] = assessment.score
            elif assessment.assessment_name == "ASQ":
                features["has_suicide_screening"] = True
        
        # Extract risk indicators
        if composite_note.risk_assessment:
            features["has_suicidal_ideation"] = (
                composite_note.risk_assessment.suicidal_ideation_status.value != "Convincingly Denies"
            )
            features["si_risk_level"] = composite_note.risk_assessment.si_overall_risk.value.lower()
            features["has_homicidal_ideation"] = (
                composite_note.risk_assessment.homicidal_ideation_status != "Convincingly Denies"
            )
        
        # Extract intervention types
        interventions_lower = [i.lower() for i in composite_note.interventions_used]
        features["uses_cbt"] = any(
            "cbt" in i or "cognitive" in i for i in interventions_lower
        )
        features["uses_dbt"] = any("dbt" in i or "dialectical" in i for i in interventions_lower)
        features["uses_motivational_interviewing"] = any(
            "motivational" in i or "mi" in i for i in interventions_lower
        )
        
        # Check for crisis intervention
        features["has_crisis_intervention"] = any(
            "crisis" in i or "emergency" in i for i in interventions_lower
        )
        
        # Extract complexity indicators from MSE
        if composite_note.mental_status_exam:
            mse = composite_note.mental_status_exam
            
            # Check for psychotic symptoms
            has_delusions = any(
                d != "No delusions" for d in mse.thought.delusions
            )
            has_hallucinations = any(
                h != "No hallucinations" for h in mse.perception.hallucinations
            )
            features["has_psychotic_symptoms"] = has_delusions or has_hallucinations
            
            # Interactive complexity (family present, interpreter, etc.)
            # Would need to be added to behavior.general_behaviors
            features["interactive_complexity"] = (
                "family present" in [b.lower() for b in mse.behavior.general_behaviors]
            )
        
        # Combine text for NLP processing
        text_parts = []
        if composite_note.subjective_report:
            text_parts.append(composite_note.subjective_report)
        if composite_note.audio_transcript:
            text_parts.append(composite_note.audio_transcript)
        if composite_note.content_of_therapy:
            text_parts.append(composite_note.content_of_therapy)
        if composite_note.clinical_summary:
            text_parts.append(composite_note.clinical_summary)
        
        features["clinical_text_for_nlp"] = " ".join(text_parts)
        
        return features
    
    def validate_note_completeness(
        self,
        composite_note: CompositeClinicalNote
    ) -> Dict[str, Any]:
        """
        Validate completeness of clinical note
        Ensures required fields are present per documentation standards
        
        Args:
            composite_note: Composite clinical note to validate
            
        Returns:
            Validation result with missing fields
        """
        issues = []
        warnings = []
        
        # Critical fields
        if not composite_note.risk_assessment:
            issues.append("Risk assessment is required for all sessions")
        
        if composite_note.duration_minutes < 15:
            issues.append(f"Session duration ({composite_note.duration_minutes} min) below minimum billable time")
        
        # Recommended fields
        if not composite_note.interventions_used:
            warnings.append("No therapeutic interventions documented - required for medical necessity")
        
        if not composite_note.progress_toward_goals:
            warnings.append("Progress toward goals not documented - breaks 'Golden Thread'")
        
        if not composite_note.subjective_report and not composite_note.audio_transcript:
            warnings.append("No subjective patient report - consider adding")
        
        # Quality checks
        if composite_note.audio_transcript and len(composite_note.audio_transcript) < 50:
            warnings.append("Audio transcript very short - verify completeness")
        
        is_valid = len(issues) == 0
        
        return {
            "valid": is_valid,
            "issues": issues,
            "warnings": warnings,
            "completeness_score": self._calculate_completeness_score(composite_note)
        }
    
    def _calculate_completeness_score(self, note: CompositeClinicalNote) -> float:
        """Calculate completeness score (0.0 to 1.0)"""
        score = 0.0
        total_components = 9
        
        if note.audio_transcript: score += 1
        if note.mental_status_exam: score += 1
        if note.risk_assessment: score += 1
        if note.standardized_assessments: score += 1
        if note.subjective_report: score += 1
        if note.interventions_used: score += 1
        if note.content_of_therapy: score += 1
        if note.progress_toward_goals: score += 1
        if note.clinical_summary: score += 1
        
        return score / total_components

