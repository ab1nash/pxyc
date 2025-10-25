"""
FHIR Condition Resource Builder

Converts Pxyc diagnosis to FHIR R4 Condition resource
"""
from fhir.resources.condition import Condition as FHIRCondition
from fhir.resources.reference import Reference
from fhir.resources.codeableconcept import CodeableConcept
from fhir.resources.coding import Coding


class ConditionBuilder:
    """Build FHIR Condition resource from Pxyc diagnosis"""
    
    def build(self, diagnosis_code: str, patient_id: str, is_primary: bool = True) -> FHIRCondition:
        """
        Convert diagnosis code to FHIR Condition resource
        
        Args:
            diagnosis_code: ICD-10 diagnosis code (e.g., "F41.1")
            patient_id: Patient ID for reference
            is_primary: Whether this is the primary diagnosis
            
        Returns:
            FHIR Condition resource
        """
        # Parse ICD-10 code (may have description after dash)
        code, description = self._parse_diagnosis(diagnosis_code)
        
        # Build code
        code_concept = self._build_code(code, description)
        
        # Subject reference (patient)
        subject = Reference(reference=f"Patient/{patient_id}")
        
        # Category (problem-list-item or encounter-diagnosis)
        category = self._build_category(is_primary)
        
        condition = FHIRCondition(
            id=f"condition-{patient_id}-{code}",
            clinicalStatus=self._build_clinical_status("active"),
            verificationStatus=self._build_verification_status("confirmed"),
            category=[category],
            code=code_concept,
            subject=subject
        )
        
        return condition
    
    def _parse_diagnosis(self, diagnosis_code: str) -> tuple:
        """
        Parse diagnosis string to extract code and description
        
        Examples:
            "F41.1" -> ("F41.1", None)
            "F41.1 - Generalized anxiety disorder" -> ("F41.1", "Generalized anxiety disorder")
        """
        if ' - ' in diagnosis_code:
            parts = diagnosis_code.split(' - ', 1)
            return parts[0].strip(), parts[1].strip()
        elif '-' in diagnosis_code and len(diagnosis_code) > 10:
            # Might have dash separator
            parts = diagnosis_code.split('-', 1)
            return parts[0].strip(), parts[1].strip()
        else:
            return diagnosis_code.strip(), None
    
    def _build_code(self, code: str, description: str = None) -> CodeableConcept:
        """Build FHIR CodeableConcept for diagnosis"""
        return CodeableConcept(
            coding=[Coding(
                system="http://hl7.org/fhir/sid/icd-10-cm",
                code=code,
                display=description
            )],
            text=description or code
        )
    
    def _build_category(self, is_primary: bool) -> CodeableConcept:
        """Build category (encounter-diagnosis for active problems)"""
        return CodeableConcept(
            coding=[Coding(
                system="http://terminology.hl7.org/CodeSystem/condition-category",
                code="encounter-diagnosis",
                display="Encounter Diagnosis"
            )]
        )
    
    def _build_clinical_status(self, status: str) -> CodeableConcept:
        """Build clinicalStatus"""
        return CodeableConcept(
            coding=[Coding(
                system="http://terminology.hl7.org/CodeSystem/condition-clinical",
                code=status,  # active, inactive, resolved
                display=status.capitalize()
            )]
        )
    
    def _build_verification_status(self, status: str) -> CodeableConcept:
        """Build verificationStatus"""
        return CodeableConcept(
            coding=[Coding(
                system="http://terminology.hl7.org/CodeSystem/condition-ver-status",
                code=status,  # confirmed, provisional, differential, etc.
                display=status.capitalize()
            )]
        )

