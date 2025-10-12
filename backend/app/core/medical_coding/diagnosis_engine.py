"""
Diagnosis Coding Engine - Maps clinical diagnoses to ICD-10-CM codes
"""
from typing import List, Dict, Any
from app.core.medical_coding.base_engine import BaseEngine
from app.models.canonical_claim import DiagnosisInfo


class DiagnosisCodingEngine(BaseEngine):
    """
    Diagnosis Coding Engine
    
    Responsible for:
    1. Translating clinical diagnoses (DSM-5 or text) to ICD-10-CM codes
    2. Assigning diagnosis pointers (A-L) for up to 12 diagnoses
    3. Linking service lines to diagnosis pointers (Box 24E)
    """
    
    # Simple DSM-5 to ICD-10-CM mapping (subset for behavioral health)
    # In production, this would come from the diagnosis_codes table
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
    
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process clinical diagnoses into ICD-10-CM codes with pointers
        
        Args:
            context: Contains service_context with clinical_diagnoses
            
        Returns:
            Updated context with 'diagnoses' key containing DiagnosisInfo list
        """
        service_context = context["service_context"]
        clinical_diagnoses = service_context.clinical_diagnoses
        
        self.log(f"Processing {len(clinical_diagnoses)} clinical diagnoses")
        
        # Map diagnoses to ICD-10-CM codes
        diagnoses_info = []
        pointer_letters = "ABCDEFGHIJKL"  # Up to 12 diagnoses for CMS-1500
        
        for idx, diagnosis_text in enumerate(clinical_diagnoses[:12]):  # Max 12
            pointer = pointer_letters[idx]
            icd10_code = self._map_to_icd10(diagnosis_text)
            
            if icd10_code:
                diagnosis_info = DiagnosisInfo(
                    pointer=pointer,
                    code=icd10_code.replace(".", ""),  # Remove decimal for CMS-1500
                    description=diagnosis_text
                )
                diagnoses_info.append(diagnosis_info)
                self.log(f"Mapped '{diagnosis_text}' -> {icd10_code} (Pointer: {pointer})")
            else:
                # If no mapping found, use default unspecified code
                self.log(f"No ICD-10 mapping found for '{diagnosis_text}', using F99", "WARN")
                diagnosis_info = DiagnosisInfo(
                    pointer=pointer,
                    code="F99",  # Unspecified mental disorder
                    description=diagnosis_text
                )
                diagnoses_info.append(diagnosis_info)
                # Add to warnings instead of errors - allow claim to proceed
                context["validation_warnings"].append(
                    f"Diagnosis '{diagnosis_text}' could not be automatically coded. Using F99 (unspecified)."
                )
        
        # Set default diagnosis pointers for service lines
        # By default, link all services to primary diagnosis (pointer A)
        context["diagnoses"] = diagnoses_info
        context["default_diagnosis_pointer"] = "A" if diagnoses_info else None
        
        return context
    
    def _map_to_icd10(self, diagnosis_text: str) -> str:
        """
        Map clinical diagnosis text to ICD-10-CM code
        
        Args:
            diagnosis_text: Clinical diagnosis description
            
        Returns:
            ICD-10-CM code or None if not found
        """
        # Normalize text for matching
        normalized = diagnosis_text.lower().strip()
        
        # Direct lookup
        if normalized in self.DSM_TO_ICD10_MAP:
            return self.DSM_TO_ICD10_MAP[normalized]
        
        # Partial matching for common variations
        for key, code in self.DSM_TO_ICD10_MAP.items():
            if key in normalized or normalized in key:
                return code
        
        # Check if already in ICD-10 format (starts with letter followed by digits)
        if len(normalized) >= 3 and normalized[0].isalpha() and normalized[1:3].isdigit():
            return diagnosis_text.upper().replace(".", "")
        
        return None

