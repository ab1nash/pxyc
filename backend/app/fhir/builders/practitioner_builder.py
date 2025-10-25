"""
FHIR Practitioner Resource Builder

Converts Pxyc provider data to FHIR R4 Practitioner resource
"""
from fhir.resources.practitioner import Practitioner as FHIRPractitioner
from fhir.resources.humanname import HumanName
from fhir.resources.identifier import Identifier


class PractitionerBuilder:
    """Build FHIR Practitioner resource from Pxyc provider data"""
    
    def build(self, pxyc_provider) -> FHIRPractitioner:
        """
        Convert Pxyc provider to FHIR Practitioner resource
        
        Args:
            pxyc_provider: Pxyc Provider model or dict
            
        Returns:
            FHIR Practitioner resource
        """
        # Handle both model and dict
        if hasattr(pxyc_provider, 'id'):
            provider_id = pxyc_provider.id
            first = pxyc_provider.first_name
            last = pxyc_provider.last_name
            middle = getattr(pxyc_provider, 'middle_name', None)
            npi = pxyc_provider.npi
            taxonomy = getattr(pxyc_provider, 'taxonomy_code', None)
            specialization = getattr(pxyc_provider, 'specialization', None)
        else:
            provider_id = pxyc_provider.get('id') or pxyc_provider.get('provider_id')
            first = pxyc_provider.get('first_name')
            last = pxyc_provider.get('last_name')
            middle = pxyc_provider.get('middle_name')
            npi = pxyc_provider.get('npi')
            taxonomy = pxyc_provider.get('taxonomy_code')
            specialization = pxyc_provider.get('specialization')
        
        # Build name
        name = self._build_name(first, last, middle)
        
        # Build identifiers (NPI is required)
        identifier = self._build_identifiers(npi, provider_id)
        
        # Build qualification (if taxonomy code available)
        qualification = self._build_qualification(taxonomy, specialization)
        
        # Build kwargs, only include non-None values
        kwargs = {
            "id": provider_id,
            "identifier": identifier
        }
        if name:
            kwargs["name"] = [name]
        if qualification:
            kwargs["qualification"] = qualification
        
        practitioner = FHIRPractitioner(**kwargs)
        
        return practitioner
    
    def _build_name(self, first: str, last: str, middle: str = None) -> HumanName:
        """Build FHIR HumanName"""
        given = [first]
        if middle:
            given.append(middle)
        
        return HumanName(
            use="official",
            family=last,
            given=given
        )
    
    def _build_identifiers(self, npi: str, provider_id: str) -> list:
        """Build FHIR Identifier list with NPI"""
        identifiers = []
        
        # NPI (National Provider Identifier) - most important
        if npi:
            identifiers.append(Identifier(
                use="official",
                system="http://hl7.org/fhir/sid/us-npi",
                value=npi
            ))
        
        # Internal provider ID
        if provider_id:
            identifiers.append(Identifier(
                use="usual",
                system="http://pxyc.health/provider-id",
                value=provider_id
            ))
        
        return identifiers if identifiers else None
    
    def _build_qualification(self, taxonomy_code: str, specialization: str) -> list:
        """Build FHIR Practitioner.qualification"""
        from fhir.resources.codeableconcept import CodeableConcept
        from fhir.resources.coding import Coding
        
        qualifications = []
        
        if taxonomy_code:
            # Build qualification dict structure
            qual_dict = {
                "code": CodeableConcept(
                    coding=[Coding(
                        system="http://nucc.org/provider-taxonomy",
                        code=taxonomy_code
                    )],
                    text=specialization if specialization else None
                ).dict()
            }
            qualifications.append(qual_dict)
        
        return qualifications if qualifications else None

