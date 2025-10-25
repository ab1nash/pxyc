"""
FHIR Coverage Resource Builder

Converts Pxyc insurance information to FHIR R4 Coverage resource
"""
from fhir.resources.coverage import Coverage as FHIRCoverage
from fhir.resources.reference import Reference
from fhir.resources.identifier import Identifier


class CoverageBuilder:
    """Build FHIR Coverage resource from Pxyc insurance data"""
    
    def build(self, pxyc_patient, pxyc_payer=None) -> FHIRCoverage:
        """
        Convert Pxyc insurance info to FHIR Coverage resource
        
        Args:
            pxyc_patient: Pxyc Patient model or dict with insurance info
            pxyc_payer: Optional Payer model for payor reference
            
        Returns:
            FHIR Coverage resource
        """
        # Extract insurance info
        if hasattr(pxyc_patient, 'insurance'):
            insurance = pxyc_patient.insurance
            patient_id = pxyc_patient.id
        else:
            insurance = pxyc_patient.get('insurance', {})
            patient_id = pxyc_patient.get('id')
        
        # Get insurance fields
        if hasattr(insurance, 'subscriber_id'):
            subscriber_id = insurance.subscriber_id
            policy_number = getattr(insurance, 'policy_number', None)
            group_number = getattr(insurance, 'group_number', None)
            relationship = getattr(insurance, 'relationship_to_subscriber', 'self')
            payer_id = getattr(insurance, 'payer_id', None)
        else:
            subscriber_id = insurance.get('subscriber_id')
            policy_number = insurance.get('policy_number')
            group_number = insurance.get('group_number')
            relationship = insurance.get('relationship_to_subscriber', 'self')
            payer_id = insurance.get('payer_id')
        
        # Build identifiers
        identifier = self._build_identifiers(subscriber_id, policy_number)
        
        # Build beneficiary reference (patient)
        beneficiary = Reference(reference=f"Patient/{patient_id}")
        
        # Build payor reference
        payor = self._build_payor_reference(pxyc_payer, payer_id)
        
        # Build relationship
        relationship_code = self._map_relationship(relationship)
        
        coverage = FHIRCoverage(
            id=f"coverage-{patient_id}",
            status="active",
            beneficiary=beneficiary,
            relationship=relationship_code,
            payor=[payor] if payor else None,
            identifier=identifier,
            class_fhir=[self._build_class(group_number)] if group_number else None
        )
        
        return coverage
    
    def _build_identifiers(self, subscriber_id: str, policy_number: str) -> list:
        """Build FHIR Identifier list"""
        identifiers = []
        
        # Member/Subscriber ID
        if subscriber_id:
            identifiers.append(Identifier(
                use="usual",
                system="http://pxyc.health/insurance-member-id",
                value=subscriber_id
            ))
        
        # Policy number
        if policy_number:
            identifiers.append(Identifier(
                use="official",
                system="http://pxyc.health/insurance-policy",
                value=policy_number
            ))
        
        return identifiers if identifiers else None
    
    def _build_payor_reference(self, pxyc_payer, payer_id: str) -> Reference:
        """Build payor reference"""
        if pxyc_payer:
            # Use payer organization
            if hasattr(pxyc_payer, 'id'):
                return Reference(
                    reference=f"Organization/{pxyc_payer.id}",
                    display=pxyc_payer.name if hasattr(pxyc_payer, 'name') else None
                )
            else:
                return Reference(
                    reference=f"Organization/{pxyc_payer.get('id')}",
                    display=pxyc_payer.get('name')
                )
        elif payer_id:
            # Just reference by ID
            return Reference(reference=f"Organization/{payer_id}")
        
        return None
    
    def _map_relationship(self, pxyc_relationship: str):
        """Map Pxyc relationship to FHIR CodeableConcept"""
        from fhir.resources.codeableconcept import CodeableConcept
        from fhir.resources.coding import Coding
        
        # Map to FHIR subscriber-relationship codes
        relationship_map = {
            'self': ('self', 'Self'),
            'spouse': ('spouse', 'Spouse'),
            'child': ('child', 'Child'),
            'other': ('other', 'Other')
        }
        
        code, display = relationship_map.get(pxyc_relationship, ('self', 'Self'))
        
        return CodeableConcept(
            coding=[Coding(
                system="http://terminology.hl7.org/CodeSystem/subscriber-relationship",
                code=code,
                display=display
            )]
        )
    
    def _build_class(self, group_number: str):
        """Build Coverage.class for group number"""
        from fhir.resources.codeableconcept import CodeableConcept
        from fhir.resources.coding import Coding
        
        return {
            "type": CodeableConcept(
                coding=[Coding(
                    system="http://terminology.hl7.org/CodeSystem/coverage-class",
                    code="group",
                    display="Group"
                )]
            ).dict(),
            "value": group_number
        }

