"""
Provider & Facility Information Engine - Retrieves and formats provider/facility data
"""
from typing import Dict, Any, Optional
from app.core.medical_coding.base_engine import BaseEngine


class ProviderFacilityEngine(BaseEngine):
    """
    Provider & Facility Information Engine
    
    Responsible for:
    1. Rendering vs Billing Provider logic
    2. Taxonomy code selection
    3. Service facility determination (Box 32)
    4. Formatting provider information for claim
    """
    
    # Taxonomy code mapping (subset for behavioral health)
    TAXONOMY_CODES = {
        "Licensed Professional Counselor": "101Y00000X",
        "Mental Health Counselor": "101YM0800X",
        "Clinical Social Worker": "1041C0700X",
        "Psychologist": "103T00000X",
        "Clinical Psychologist": "103TC0700X",
        "Psychiatrist": "2084P0800X",
        "Psychiatric Nurse Practitioner": "363LP0200X",
        "Licensed Marriage and Family Therapist": "106H00000X"
    }
    
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process provider and facility information
        
        Args:
            context: Contains service_context with provider IDs
            
        Returns:
            Updated context with provider and facility information
        """
        service_context = context["service_context"]
        
        self.log("Processing provider and facility information")
        
        # Get payer information
        context["payer_info"] = self._get_payer_info(service_context)
        
        # Get insured information
        context["insured_info"] = self._get_insured_info(service_context)
        
        # Get rendering provider info
        context["rendering_provider"] = self._get_provider_info(
            service_context.rendering_provider_id,
            "rendering"
        )
        
        # Get billing provider info
        context["billing_provider"] = self._get_provider_info(
            service_context.billing_provider_id,
            "billing"
        )
        
        # Determine service facility (if different from billing location)
        context["service_facility"] = self._get_service_facility(service_context, context)
        
        return context
    
    def _normalize_insurance_type(self, payer_type: str) -> str:
        """
        Normalize various insurance type strings to valid enum values
        
        Args:
            payer_type: Raw insurance type string
            
        Returns:
            Valid InsuranceType enum value
        """
        if not payer_type:
            return "GROUP_HEALTH_PLAN"
        
        payer_type_upper = str(payer_type).upper()
        
        # Direct matches
        valid_types = ["MEDICARE", "MEDICAID", "TRICARE", "CHAMPVA", "GROUP_HEALTH_PLAN", "FECA_BLK_LUNG", "OTHER"]
        if payer_type_upper in valid_types:
            return payer_type_upper
        
        # Common aliases
        if "COMMERCIAL" in payer_type_upper or "PRIVATE" in payer_type_upper or "EMPLOYER" in payer_type_upper:
            return "GROUP_HEALTH_PLAN"
        if "MEDICARE" in payer_type_upper:
            return "MEDICARE"
        if "MEDICAID" in payer_type_upper or "MEDI-CAL" in payer_type_upper:
            return "MEDICAID"
        if "TRICARE" in payer_type_upper or "MILITARY" in payer_type_upper:
            return "TRICARE"
        if "CHAMPVA" in payer_type_upper or "VA" in payer_type_upper:
            return "CHAMPVA"
        if "FECA" in payer_type_upper or "BLACK LUNG" in payer_type_upper or "WORKERS" in payer_type_upper:
            return "FECA_BLK_LUNG"
        
        # Default to OTHER for unrecognized types
        return "OTHER"
    
    def _get_payer_info(self, service_context) -> dict:
        """
        Extract payer information from insurance info
        
        Args:
            service_context: ServiceContextObject
            
        Returns:
            Dict with payer information
        """
        insurance = service_context.insurance_info
        raw_type = insurance.get("payer_type") or insurance.get("insurance_type", "GROUP_HEALTH_PLAN")
        
        return {
            "payer_id": insurance.get("payer_id"),
            "name": insurance.get("insurance_name", ""),
            "address": insurance.get("payer_address", ""),
            "city": insurance.get("payer_city"),
            "state": insurance.get("payer_state"),
            "zip_code": insurance.get("payer_zip"),
            "type": self._normalize_insurance_type(raw_type)
        }
    
    def _get_insured_info(self, service_context) -> dict:
        """
        Extract insured person information
        
        Args:
            service_context: ServiceContextObject
            
        Returns:
            Dict with insured information
        """
        insurance = service_context.insurance_info
        patient_demographics = service_context.patient_demographics
        
        # Check relationship
        relationship = insurance.get("relationship_to_subscriber", "self")
        
        # If self, use patient info
        if relationship == "self":
            insured_name = "SAME"
            insured_address = "SAME"
        else:
            insured_name = insurance.get("insured_name", "")
            insured_address = insurance.get("insured_address", "")
        
        return {
            "name": insured_name if insured_name != "SAME" else f"{patient_demographics.get('last_name', '')}, {patient_demographics.get('first_name', '')}",
            "member_id": insurance.get("subscriber_id", ""),
            "group_number": insurance.get("group_number"),
            "date_of_birth": insurance.get("insured_dob") if relationship != "self" else patient_demographics.get("date_of_birth"),
            "sex": insurance.get("insured_sex") if relationship != "self" else patient_demographics.get("gender"),
            "address": insured_address if insured_address != "SAME" else patient_demographics.get("address"),
            "relationship_to_patient": relationship
        }
    
    def _get_provider_info(self, provider_id: str, provider_type: str) -> dict:
        """
        Get provider information
        
        In production, this would query the User/Provider tables
        For now, return mock data structure
        
        Args:
            provider_id: Provider identifier
            provider_type: "rendering" or "billing"
            
        Returns:
            Dict with provider information
        """
        # Mock provider data - in production, query from database
        # This would use: User model for rendering provider, Organization for billing
        
        if provider_type == "rendering":
            return {
                "full_name": "John Smith, LCSW",
                "npi": "1234567890",
                "taxonomy_code": self.TAXONOMY_CODES["Clinical Social Worker"],
                "credentials": "LCSW",
                "address": None,  # Not typically needed for rendering provider
                "phone": None
            }
        else:  # billing
            return {
                "full_name": "Behavioral Health Clinic",
                "npi": "9876543210",
                "taxonomy_code": "261QM0801X",  # Clinic/Center, Mental Health
                "credentials": None,
                "address": "123 Main Street, Suite 100, Anytown, ST 12345",
                "phone": "(555) 123-4567"
            }
    
    def _get_service_facility(self, service_context, context: dict) -> Optional[dict]:
        """
        Determine if service facility differs from billing provider
        
        Per CMS-1500 rules, Box 32 is completed only if service location
        differs from billing provider's address
        
        Args:
            service_context: ServiceContextObject
            context: Full context with billing provider info
            
        Returns:
            Service facility info dict or None
        """
        appointment_details = service_context.appointment_details
        location_id = appointment_details.get("location_id")
        
        # If no specific location or same as billing, return None
        # In production, compare appointment.location_id to billing_provider.primary_location_id
        
        # For now, return None (most common case for small practices)
        return None
    
    def _get_taxonomy_code(self, provider_credential: str) -> str:
        """
        Get taxonomy code for provider credential
        
        Args:
            provider_credential: Provider credential/title
            
        Returns:
            10-character taxonomy code
        """
        return self.TAXONOMY_CODES.get(provider_credential, "103T00000X")  # Default to Psychologist

