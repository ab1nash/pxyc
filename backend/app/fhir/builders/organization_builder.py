"""
FHIR Organization Resource Builder

Converts Pxyc organization data to FHIR R4 Organization resource
"""
from fhir.resources.organization import Organization as FHIROrganization
from fhir.resources.identifier import Identifier
from fhir.resources.address import Address
from fhir.resources.contactpoint import ContactPoint


class OrganizationBuilder:
    """Build FHIR Organization resource from Pxyc organization data"""
    
    def build(self, pxyc_org) -> FHIROrganization:
        """
        Convert Pxyc organization to FHIR Organization resource
        
        Args:
            pxyc_org: Pxyc Organization model or dict
            
        Returns:
            FHIR Organization resource
        """
        # Handle both model and dict
        if hasattr(pxyc_org, 'id'):
            org_id = pxyc_org.id
            name = pxyc_org.name
            npi = pxyc_org.npi
            tax_id = getattr(pxyc_org, 'tax_id', None)
            phone = getattr(pxyc_org, 'phone', None)
            email = getattr(pxyc_org, 'email', None)
            fax = getattr(pxyc_org, 'fax', None)
            # Address fields
            street = getattr(pxyc_org, 'address_street', None)
            city = getattr(pxyc_org, 'address_city', None)
            state = getattr(pxyc_org, 'address_state', None)
            zip_code = getattr(pxyc_org, 'address_zip', None)
        else:
            org_id = pxyc_org.get('id') or pxyc_org.get('organization_id')
            name = pxyc_org.get('name')
            npi = pxyc_org.get('npi')
            tax_id = pxyc_org.get('tax_id')
            phone = pxyc_org.get('phone')
            email = pxyc_org.get('email')
            fax = pxyc_org.get('fax')
            # Address might be nested
            address_dict = pxyc_org.get('address', {})
            street = address_dict.get('street') if address_dict else None
            city = address_dict.get('city') if address_dict else None
            state = address_dict.get('state') if address_dict else None
            zip_code = address_dict.get('zip') if address_dict else None
        
        # Build identifiers (NPI and Tax ID)
        identifier = self._build_identifiers(npi, tax_id, org_id)
        
        # Build address
        address = self._build_address(street, city, state, zip_code)
        
        # Build telecom
        telecom = self._build_telecom(phone, email, fax)
        
        # Build kwargs, only include non-None values
        kwargs = {
            "id": org_id,
            "identifier": identifier,
            "name": name
        }
        if address:
            kwargs["address"] = [address]
        if telecom:
            kwargs["telecom"] = telecom
        
        organization = FHIROrganization(**kwargs)
        
        return organization
    
    def _build_identifiers(self, npi: str, tax_id: str, org_id: str) -> list:
        """Build FHIR Identifier list"""
        identifiers = []
        
        # NPI (National Provider Identifier)
        if npi:
            identifiers.append(Identifier(
                use="official",
                system="http://hl7.org/fhir/sid/us-npi",
                value=npi
            ))
        
        # Tax ID (EIN)
        if tax_id:
            identifiers.append(Identifier(
                use="official",
                system="urn:oid:2.16.840.1.113883.4.4",  # US Employer Identification Number
                value=tax_id
            ))
        
        # Internal organization ID
        if org_id:
            identifiers.append(Identifier(
                use="usual",
                system="http://pxyc.health/organization-id",
                value=org_id
            ))
        
        return identifiers if identifiers else None
    
    def _build_address(self, street: str, city: str, state: str, zip_code: str) -> Address:
        """Build FHIR Address"""
        if not street and not city:
            return None
        
        return Address(
            use="work",
            type="physical",
            line=[street] if street else None,
            city=city,
            state=state,
            postalCode=zip_code,
            country="US"
        )
    
    def _build_telecom(self, phone: str, email: str, fax: str) -> list:
        """Build FHIR ContactPoint list"""
        telecom = []
        
        if phone:
            telecom.append(ContactPoint(
                system="phone",
                value=phone,
                use="work"
            ))
        
        if email:
            telecom.append(ContactPoint(
                system="email",
                value=email
            ))
        
        if fax:
            telecom.append(ContactPoint(
                system="fax",
                value=fax,
                use="work"
            ))
        
        return telecom if telecom else None

