"""
ICD-10 and DSM-5 Code Prediction Service
AI-powered diagnosis code extraction from clinical notes
Reuses existing DiagnosisCodingEngine and adds NLP
"""
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from app.core.ai_core.vertex_client import VertexAIClient
from app.models.questionnaire import CompositeClinicalNote
from app.services.ai.ai_data_handler import AIDataHandler
from app.core.logging_core import Logger, LogAction
import re
import time


class DiagnosisPredictionService(VertexAIClient):
    """
    Extract and predict diagnosis codes from clinical documentation
    
    Features:
    - NLP extraction from clinical notes
    - DSM-5 to ICD-10 mapping (reuses existing mappings)
    - Severity assessment from structured data
    - Multiple diagnosis support
    """

    # Reuse DSM-5 to ICD-10 mapping from DiagnosisCodingEngine
    # This is the same mapping used by the claims module
    DSM_TO_ICD10_MAP = {
        "major depressive disorder, single episode": "F32.9",
        "major depressive disorder, recurrent": "F33.9",
        "major depressive disorder, recurrent, moderate": "F33.1",
        "major depressive disorder, recurrent, severe": "F33.2",
        "generalized anxiety disorder": "F41.1",
        "panic disorder": "F41.0",
        "social anxiety disorder": "F40.10",
        "post-traumatic stress disorder": "F43.10",
        "ptsd": "F43.10",
        "adjustment disorder with anxiety": "F43.22",
        "adjustment disorder with depressed mood": "F43.21",
        "bipolar i disorder, current episode manic": "F31.10",
        "bipolar ii disorder": "F31.81",
        "attention-deficit/hyperactivity disorder": "F90.9",
        "adhd": "F90.9",
        "obsessive-compulsive disorder": "F42.9",
        "ocd": "F42.9",
        "anorexia nervosa, restricting type": "F50.01",
        "anorexia nervosa, binge-eating/purging type": "F50.02",
        "bulimia nervosa": "F50.2",
        "alcohol use disorder, moderate": "F10.20",
        "alcohol use disorder, severe": "F10.20",
        "cannabis use disorder": "F12.20",
        "opioid use disorder": "F11.20",
        "schizophrenia": "F20.9",
        "schizoaffective disorder": "F25.9",
        "borderline personality disorder": "F60.3",
        "antisocial personality disorder": "F60.2"
    }

    # Clinical keywords that indicate specific diagnoses
    DIAGNOSIS_KEYWORDS = {
        "F32.9": ["depression", "depressed", "low mood", "anhedonia", "hopeless"],
        "F33.9": ["recurrent depression", "chronic depression", "major depressive"],
        "F41.1": ["generalized anxiety", "gad", "worry", "anxious"],
        "F41.0": ["panic", "panic attack", "panic disorder"],
        "F40.10": ["social anxiety", "social phobia"],
        "F43.10": ["ptsd", "post-traumatic", "trauma", "flashback"],
        "F43.22": ["adjustment disorder", "stress reaction", "difficulty adjusting"],
        "F31.10": ["bipolar", "manic episode", "mania"],
        "F90.9": ["adhd", "attention deficit", "hyperactivity"],
        "F42.9": ["ocd", "obsessive", "compulsive"],
        "F10.20": ["alcohol use", "alcohol abuse", "drinking problem"],
        "F12.20": ["cannabis", "marijuana use"],
        "F11.20": ["opioid use", "opioid dependence"],
        "F60.3": ["borderline personality", "bpd"],
        "F20.9": ["schizophrenia", "psychosis", "hallucinations"]
    }

    # Severity indicators
    SEVERITY_KEYWORDS = {
        "mild": ["mild", "slight", "minimal"],
        "moderate": ["moderate"],
        "severe": ["severe", "marked", "extreme", "significant"]
    }

    def __init__(self, db: Optional[Session] = None):
        super().__init__()
        self.data_handler = AIDataHandler()
        self.db = db

    def predict_diagnosis_codes(
        self,
        clinical_note: CompositeClinicalNote,
        user_id: str,
        clinic_id: str,
        state: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Extract and predict diagnosis codes from clinical documentation

        Args:
            clinical_note: Composite clinical note with assessment data
            user_id: Provider ID
            clinic_id: Clinic ID
            state: State code (e.g., "CA", "NY") for state-specific code filtering

        Returns:
            Dictionary with predicted ICD-10 and DSM-5 codes
        """
        start_time = time.time()

        try:
            # Log transient access to identified data
            self.data_handler.log_identified_data_access(
                service_name="diagnosis_prediction",
                operation="predict",
                session_id=clinical_note.session_id,
                user_id=user_id,
                clinic_id=clinic_id,
                purpose="real_time_diagnosis_prediction"
            )

            self._log_ai_request(
                service="diagnosis_prediction",
                operation="predict",
                user_id=user_id,
                clinic_id=clinic_id,
                metadata={"session_id": clinical_note.session_id}
            )

            # Extract diagnoses from clinical note
            extracted_diagnoses = self._extract_diagnoses_from_text(clinical_note)

            # Map to ICD-10 codes using DSM mapping
            icd10_predictions = []
            for diag in extracted_diagnoses:
                icd10_code = self._map_to_icd10(diag["text"])
                if icd10_code:
                    icd10_predictions.append({
                        "icd10_code": icd10_code,
                        "dsm5_description": diag["text"],
                        "confidence": diag["confidence"],
                        "source": diag["source"],
                        "justification": diag["justification"]
                    })

            # Add codes from standardized assessments
            assessment_codes = self._extract_from_assessments(clinical_note)

            # Merge with deduplication (keep highest confidence for each code)
            code_map = {}
            for pred in icd10_predictions + assessment_codes:
                code = pred["icd10_code"]
                if code not in code_map or pred["confidence"] > code_map[code]["confidence"]:
                    code_map[code] = pred

            icd10_predictions = list(code_map.values())

            # Sort by confidence
            icd10_predictions.sort(key=lambda x: x["confidence"], reverse=True)

            processing_time = int((time.time() - start_time) * 1000)

            result = {
                "success": True,
                "session_id": clinical_note.session_id,
                "predictions": icd10_predictions,
                "processing_time_ms": processing_time
            }

            self._log_ai_response(
                service="diagnosis_prediction",
                operation="predict",
                success=True,
                user_id=user_id,
                clinic_id=clinic_id,
                metadata={
                    "session_id": clinical_note.session_id,
                    "predictions_count": len(icd10_predictions),
                    "processing_time_ms": processing_time
                }
            )

            return result

        except Exception as e:
            return self._handle_vertex_error(
                error=e,
                operation="predict_diagnosis_codes",
                context={
                    "session_id": clinical_note.session_id,
                    "user_id": user_id,
                    "clinic_id": clinic_id
                }
            )

    def _extract_diagnoses_from_text(self, note: CompositeClinicalNote) -> List[Dict[str, Any]]:
        """
        Extract diagnosis terms from clinical text using NLP
        
        Args:
            note: Clinical note with text fields
            
        Returns:
            List of extracted diagnoses with confidence scores
        """
        # Build text corpus
        text_parts = []
        if note.subjective_report:
            text_parts.append(("subjective", note.subjective_report))
        if note.audio_transcript:
            text_parts.append(("transcript", note.audio_transcript))
        if note.clinical_summary:
            text_parts.append(("summary", note.clinical_summary))

        combined_text = " ".join([text for _, text in text_parts]).lower()

        # Extract diagnoses using keyword matching
        extracted = []
        for icd10_code, keywords in self.DIAGNOSIS_KEYWORDS.items():
            for keyword in keywords:
                if keyword in combined_text:
                    # Find which section mentioned it
                    source_section = "clinical_note"
                    for section_name, section_text in text_parts:
                        if keyword in section_text.lower():
                            source_section = section_name
                            break

                    # Get DSM-5 description from reverse mapping
                    dsm_description = self._get_dsm_description(icd10_code)

                    # Assess severity
                    severity = self._assess_severity(combined_text, keyword)

                    # Calculate confidence based on keyword match and context
                    confidence = self._calculate_diagnosis_confidence(
                        keyword, combined_text, source_section
                    )

                    extracted.append({
                        "text": dsm_description or keyword.title(),
                        "icd10_code": icd10_code,
                        "confidence": confidence,
                        "source": source_section,
                        "severity": severity,
                        "justification": f"Identified '{keyword}' in {source_section}"
                    })
                    break  # Only match once per code

        # Remove duplicates (same code)
        seen_codes = set()
        unique_diagnoses = []
        for diag in extracted:
            if diag["icd10_code"] not in seen_codes:
                seen_codes.add(diag["icd10_code"])
                unique_diagnoses.append(diag)

        return unique_diagnoses

    def _extract_from_assessments(self, note: CompositeClinicalNote) -> List[Dict[str, Any]]:
        """
        Extract diagnosis codes from standardized assessments (PHQ-9, GAD-7)
        
        Args:
            note: Clinical note with standardized assessments
            
        Returns:
            List of diagnosis predictions based on assessment scores
        """
        predictions = []

        for assessment in note.standardized_assessments:
            if assessment.assessment_name == "PHQ-9" and assessment.score:
                if assessment.score >= 10:
                    # Depression indicated
                    severity = "severe" if assessment.score >= 20 else "moderate"
                    predictions.append({
                        "icd10_code": "F33.1" if severity == "moderate" else "F33.2",
                        "dsm5_description": f"Major Depressive Disorder, {severity}",
                        "confidence": 0.85,
                        "source": "standardized_assessment",
                        "severity": severity,
                        "justification": f"PHQ-9 score: {assessment.score} ({assessment.interpretation})"
                    })

            elif assessment.assessment_name == "GAD-7" and assessment.score:
                if assessment.score >= 10:
                    # Anxiety indicated
                    predictions.append({
                        "icd10_code": "F41.1",
                        "dsm5_description": "Generalized Anxiety Disorder",
                        "confidence": 0.85,
                        "source": "standardized_assessment",
                        "severity": "moderate" if assessment.score < 15 else "severe",
                        "justification": f"GAD-7 score: {assessment.score} ({assessment.interpretation})"
                    })

        return predictions

    def _map_to_icd10(self, diagnosis_text: str) -> Optional[str]:
        """
        Map clinical diagnosis text to ICD-10-CM code
        Reuses logic from DiagnosisCodingEngine
        """
        normalized = diagnosis_text.lower().strip()

        # Direct lookup
        if normalized in self.DSM_TO_ICD10_MAP:
            return self.DSM_TO_ICD10_MAP[normalized]

        # Partial matching
        for key, code in self.DSM_TO_ICD10_MAP.items():
            if key in normalized or normalized in key:
                return code

        # Check if already in ICD-10 format
        if len(normalized) >= 3 and normalized[0].isalpha() and normalized[1:3].isdigit():
            return diagnosis_text.upper().replace(".", "")

        return None

    def _get_dsm_description(self, icd10_code: str) -> Optional[str]:
        """Get DSM-5 description for ICD-10 code"""
        # Reverse lookup in DSM mapping
        for dsm_text, code in self.DSM_TO_ICD10_MAP.items():
            if code == icd10_code:
                return dsm_text.title()
        return None

    def _assess_severity(self, text: str, diagnosis_keyword: str) -> Optional[str]:
        """Assess diagnosis severity from text context"""
        # Look for severity keywords near the diagnosis keyword
        text_lower = text.lower()

        # Find position of diagnosis keyword
        keyword_pos = text_lower.find(diagnosis_keyword)
        if keyword_pos == -1:
            return None

        # Check surrounding text (50 chars before and after)
        context = text_lower[max(0, keyword_pos-50):min(len(text_lower), keyword_pos+50)]

        for severity, keywords in self.SEVERITY_KEYWORDS.items():
            if any(kw in context for kw in keywords):
                return severity

        return None

    def _calculate_diagnosis_confidence(
        self,
        keyword: str,
        text: str,
        source: str
    ) -> float:
        """
        Calculate confidence score for diagnosis prediction
        
        Args:
            keyword: Matched keyword
            text: Full clinical text
            source: Source section (subjective, transcript, summary)
            
        Returns:
            Confidence score 0.0-1.0
        """
        confidence = 0.70  # Base confidence for keyword match

        # Higher confidence if keyword appears multiple times
        count = text.lower().count(keyword)
        if count > 1:
            confidence += 0.05 * min(count - 1, 3)  # Cap at +0.15

        # Higher confidence if from clinical summary
        if source == "summary":
            confidence += 0.10
        elif source == "transcript":
            confidence += 0.05

        # Check for severity qualifiers
        if any(sev in text.lower() for sevs in self.SEVERITY_KEYWORDS.values() for sev in sevs):
            confidence += 0.05

        return min(confidence, 0.95)

    def get_supported_diagnoses(self) -> List[Dict[str, str]]:
        """Get list of all supported diagnosis mappings"""
        return [
            {
                "dsm5_description": dsm_text.title(),
                "icd10_code": icd10_code
            }
            for dsm_text, icd10_code in self.DSM_TO_ICD10_MAP.items()
        ]

    def get_codes_from_database(
        self, clinic_id: str, state: Optional[str] = None
    ) -> Dict[str, List[Dict[str, str]]]:
        """
        Fetch ICD and DSM codes from database, optionally filtered by state

        This supplements the hardcoded mappings with dynamically fetched codes
        including state-specific codes stored via the code update service

        Args:
            clinic_id: Clinic ID
            state: State code (e.g., "CA", "NY") for state-specific filtering

        Returns:
            Dictionary with 'icd_codes' and 'dsm_codes' lists
        """
        if not self.db:
            return {"icd_codes": [], "dsm_codes": []}

        from app.repositories.medical_code_repository import MedicalCodeRepository
        from app.models.database_models import CodeType

        repo = MedicalCodeRepository(self.db)

        # Fetch ICD codes
        icd_codes = repo.get_codes_by_type(
            clinic_id=clinic_id, code_type=CodeType.ICD, state=state
        )

        # Fetch DSM codes
        dsm_codes = repo.get_codes_by_type(
            clinic_id=clinic_id, code_type=CodeType.DSM, state=state
        )

        return {
            "icd_codes": [
                {
                    "code": code.code,
                    "description": code.description,
                    "category": code.category,
                    "state": code.state,
                    "is_state_specific": code.is_state_specific,
                }
                for code in icd_codes
            ],
            "dsm_codes": [
                {
                    "code": code.code,
                    "description": code.description,
                    "category": code.category,
                    "state": code.state,
                    "is_state_specific": code.is_state_specific,
                }
                for code in dsm_codes
            ],
        }
