"""
FHIR Patient Resource Builder

Converts Pxyc patient data to FHIR R4 Patient resource
"""
from typing import Union
from fhir.resources.patient import Patient as FHIRPatient
from fhir.resources.humanname import HumanName
from fhir.resources.address import Address
from fhir.resources.contactpoint import ContactPoint
from fhir.resources.identifier import Identifier


class PatientBuilder:
    """Build FHIR Patient resource from Pxyc patient data"""
    
    def build(self, pxyc_patient) -> FHIRPatient:
        """
        Convert Pxyc patient to FHIR Patient resource
        
        Args:
            pxyc_patient: Pxyc Patient model or dict with demographics
            
        Returns:
            FHIR Patient resource
        """
        # Handle both domain model and dict
        if hasattr(pxyc_patient, 'demographics'):
            demographics = pxyc_patient.demographics
            patient_id = pxyc_patient.id
        else:
            demographics = pxyc_patient.get('demographics', {})
            patient_id = pxyc_patient.get('id')
        
        # Build name
        name = self._build_name(demographics)
        
        # Build address
        address = self._build_address(demographics)
        
        # Build telecom (phone, email)
        telecom = self._build_telecom(demographics)
        
        # Map gender
        gender = self._map_gender(demographics.get('gender') if isinstance(demographics, dict) else demographics.gender)
        
        # Build identifiers (could include MRN, SSN, etc.)
        identifier = self._build_identifiers(patient_id, demographics)
        
        # Create FHIR Patient (only include non-None values)
        birth_date = demographics.get('date_of_birth') if isinstance(demographics, dict) else demographics.date_of_birth
        if birth_date:
            # Convert datetime/date to FHIR date string (YYYY-MM-DD)
            if hasattr(birth_date, 'strftime'):
                birth_date = birth_date.strftime("%Y-%m-%d")
        
        kwargs = {
            "id": patient_id,
            "identifier": identifier,
            "gender": gender,
            "birthDate": birth_date
        }
        if name:
            kwargs["name"] = [name]
        if address:
            kwargs["address"] = [address]
        if telecom:
            kwargs["telecom"] = telecom
        
        patient = FHIRPatient(**kwargs)
        
        return patient
    
    def _build_name(self, demographics) -> HumanName:
        """Build FHIR HumanName from demographics"""
        if isinstance(demographics, dict):
            first = demographics.get('first_name')
            last = demographics.get('last_name')
            middle = demographics.get('middle_name')
        else:
            first = demographics.first_name
            last = demographics.last_name
            middle = getattr(demographics, 'middle_name', None)
        
        given = [first]
        if middle:
            given.append(middle)
        
        return HumanName(
            use="official",
            family=last,
            given=given
        )
    
    def _build_address(self, demographics) -> Address:
        """Build FHIR Address from demographics"""
        if isinstance(demographics, dict):
            street = demographics.get('address')
            city = demographics.get('city')
            state = demographics.get('state')
            postal = demographics.get('zip_code')
        else:
            street = demographics.address
            city = demographics.city
            state = demographics.state
            postal = demographics.zip_code
        
        if not street and not city:
            return None
        
        return Address(
            use="home",
            type="physical",
            line=[street] if street else None,
            city=city,
            state=state,
            postalCode=postal,
            country="US"
        )
    
    def _build_telecom(self, demographics) -> list:
        """Build FHIR ContactPoint list"""
        telecom = []
        
        # Phone
        phone = demographics.get('phone') if isinstance(demographics, dict) else getattr(demographics, 'phone', None)
        if phone:
            telecom.append(ContactPoint(
                system="phone",
                value=phone,
                use="home"
            ))
        
        # Email
        email = demographics.get('email') if isinstance(demographics, dict) else getattr(demographics, 'email', None)
        if email:
            telecom.append(ContactPoint(
                system="email",
                value=email
            ))
        
        return telecom if telecom else None
    
    def _map_gender(self, pxyc_gender: str) -> str:
        """Map Pxyc gender code to FHIR gender code"""
        gender_map = {
            'M': 'male',
            'F': 'female',
            'O': 'other',
            'U': 'unknown'
        }
        return gender_map.get(pxyc_gender, 'unknown')
    
    def _build_identifiers(self, patient_id: str, demographics) -> list:
        """Build FHIR Identifier list"""
        identifiers = []
        
        # Patient ID
        if patient_id:
            identifiers.append(Identifier(
                use="usual",
                system="http://pxyc.health/patient-id",
                value=patient_id
            ))
        
        # Could add SSN, MRN, etc. here if available
        
        return identifiers if identifiers else None

