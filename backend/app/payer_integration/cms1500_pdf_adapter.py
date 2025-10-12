"""
CMS-1500 PDF Adapter - Generates filled CMS-1500 (02/12) PDF forms

This adapter transforms a CanonicalClaimModel into a populated CMS-1500 PDF
following NUCC standards and payer-specific requirements.
"""
from typing import Dict, Any
from datetime import datetime
import os
from PyPDFForm import FormWrapper
from app.payer_integration.base_adapter import PayerIntegrationAdapter
from app.models.canonical_claim import CanonicalClaimModel


class CMS1500PDFAdapter(PayerIntegrationAdapter):
    """
    CMS-1500 PDF Generation Adapter
    
    Transforms CanonicalClaimModel to filled CMS-1500 (02/12) PDF form
    
    Note: This is a simplified version. In production with an actual PDF template:
    - Would use PyPDFForm library to fill PDF form fields
    - Would handle pagination for >6 service lines
    - Would apply strict NUCC formatting rules
    """
    
    def __init__(self, template_path: str = None):
        """
        Initialize adapter with PDF template
        
        Args:
            template_path: Path to blank CMS-1500 fillable PDF template
        """
        if template_path is None:
            # Default to the CMS-1500 template in backend/data
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            template_path = os.path.join(base_dir, "data", "form-cms1500.pdf")
        
        self.template_path = template_path
        self.log(f"Initialized CMS-1500 PDF Adapter (template: {template_path})")
    
    def generate(self, canonical_claim: CanonicalClaimModel) -> bytes:
        """
        Generate CMS-1500 PDF from canonical claim
        
        Args:
            canonical_claim: The canonical claim model
            
        Returns:
            Bytes of generated PDF file
        """
        self.log(f"Generating CMS-1500 PDF for claim {canonical_claim.claim_id}")
        
        # Validate claim
        if not self.validate_claim(canonical_claim):
            raise ValueError(f"Claim validation failed: {canonical_claim.validation_errors}")
        
        # Transform canonical model to flat field dictionary
        field_dict = self._transform_to_cms1500_fields(canonical_claim)
        
        try:
            # Fill the PDF form
            form = FormWrapper(self.template_path)
            filled_form = form.fill(field_dict, flatten=False)
            pdf_bytes = filled_form.read()
            
            self.log(f"Successfully generated CMS-1500 PDF ({len(pdf_bytes)} bytes, editable)")
            return pdf_bytes
        except Exception as e:
            self.log(f"Error filling PDF template: {str(e)}", level="ERROR")
            raise ValueError(f"Failed to generate PDF: {str(e)}")
    
    def _transform_to_cms1500_fields(self, claim: CanonicalClaimModel) -> Dict[str, Any]:
        """
        Transform CanonicalClaimModel to flat CMS-1500 field dictionary
        
        Maps the hierarchical claim model to actual PDF form field names
        
        Args:
            claim: CanonicalClaimModel
            
        Returns:
            Dictionary with PDF field names as keys
        """
        fields = {}
        patient = claim.patient
        
        # Carrier Block - Payer Name & Address (top of form)
        fields["insurance_name"] = claim.payer.name
        fields["insurance_address"] = claim.payer.address or ""
        fields["insurance_city_state_zip"] = self._format_city_state_zip(
            claim.payer.city, claim.payer.state, claim.payer.zip_code
        )
        
        # Box 1 - Type of Insurance (0-6: Medicare, Medicaid, Tricare, CHAMPVA, Group, FECA, Other)
        insurance_type = (claim.payer.type or "OTHER")
        if hasattr(insurance_type, 'value'):
            insurance_type = insurance_type.value
        insurance_type = str(insurance_type).upper()
        
        if "MEDICARE" in insurance_type:
            fields["insurance_type"] = 0
        elif "MEDICAID" in insurance_type:
            fields["insurance_type"] = 1
        elif "TRICARE" in insurance_type:
            fields["insurance_type"] = 2
        elif "CHAMPVA" in insurance_type:
            fields["insurance_type"] = 3
        elif "GROUP" in insurance_type:
            fields["insurance_type"] = 4
        elif "FECA" in insurance_type or "BLK_LUNG" in insurance_type:
            fields["insurance_type"] = 5
        else:
            fields["insurance_type"] = 6  # Other
        
        # Box 1a - Insured's ID Number
        fields["insurance_id"] = self._truncate(claim.insured.member_id, 29)
        
        # Box 2 - Patient's Name
        fields["pt_name"] = self._format_patient_name(
            patient.get("last_name", ""),
            patient.get("first_name", ""),
            patient.get("middle_initial", "")
        )
        
        # Box 3 - Patient's Birth Date, Sex
        dob = patient.get("date_of_birth", "")
        if dob:
            try:
                dt = datetime.fromisoformat(dob)
                fields["birth_mm"] = dt.strftime("%m")
                fields["birth_dd"] = dt.strftime("%d")
                fields["birth_yy"] = dt.strftime("%Y")
            except:
                pass
        
        # Sex: 0=Male, 1=Female
        fields["sex"] = 0 if patient.get("gender", "").upper() == "M" else 1
        
        # Box 4 - Insured's Name
        fields["ins_name"] = claim.insured.name if claim.insured.name != "SAME" else "SAME"
        
        # Box 5 - Patient's Address
        fields["pt_street"] = patient.get("address", "")
        fields["pt_city"] = patient.get("city", "")
        fields["pt_state"] = patient.get("state", "")
        fields["pt_zip"] = self._format_zip(patient.get("zip_code", ""))
        phone = patient.get("phone", "")
        if phone and len(phone) >= 10:
            fields["pt_AreaCode"] = phone[:3]
            fields["pt_phone"] = phone[3:]
        
        # Box 6 - Patient Relationship to Insured (0=Self, 1=Spouse, 2=Child, 3=Other)
        relationship = claim.insured.relationship_to_patient.lower()
        if relationship == "self":
            fields["rel_to_ins"] = 0
        elif relationship == "spouse":
            fields["rel_to_ins"] = 1
        elif relationship == "child":
            fields["rel_to_ins"] = 2
        else:
            fields["rel_to_ins"] = 3
        
        # Box 7 - Insured's Address (if different)
        if claim.insured.address and claim.insured.address != "SAME":
            fields["ins_street"] = claim.insured.address
            fields["ins_city"] = getattr(claim.insured, 'city', None) or ""
            fields["ins_state"] = getattr(claim.insured, 'state', None) or ""
            fields["ins_zip"] = self._format_zip(getattr(claim.insured, 'zip_code', None) or "")
        
        # Box 10a-c - Patient's Condition Related To (0=No, 1=Yes)
        fields["employment"] = 1 if claim.claim_details.patient_condition_related_to.get("employment") else 0
        fields["pt_auto_accident"] = 1 if claim.claim_details.patient_condition_related_to.get("auto_accident") else 0
        fields["other_accident"] = 1 if claim.claim_details.patient_condition_related_to.get("other_accident") else 0
        
        # Box 11 - Insured's Policy Group Number
        fields["ins_policy"] = claim.insured.group_number or ""
        
        # Box 12 - Patient's Signature
        fields["pt_signature"] = "Signature on File"
        fields["pt_date"] = datetime.now().strftime("%m/%d/%Y")
        
        # Box 13 - Insured's Signature
        fields["ins_signature"] = "Signature on File"
        
        # Box 23 - Prior Authorization Number
        fields["prior_auth"] = claim.claim_details.prior_authorization_number or ""
        
        # Box 21 - Diagnosis Codes (up to 12)
        for idx, diagnosis in enumerate(claim.diagnoses[:12], 1):
            fields[f"diagnosis{idx}"] = diagnosis.code
        
        # Box 24 - Service Lines (up to 6 per page)
        for idx, line in enumerate(claim.service_lines[:6], 1):
            # Dates
            dos_from = self._parse_date(line.date_of_service)
            if dos_from:
                fields[f"sv{idx}_mm_from"] = dos_from.strftime("%m")
                fields[f"sv{idx}_dd_from"] = dos_from.strftime("%d")
                fields[f"sv{idx}_yy_from"] = dos_from.strftime("%Y")
            
            dos_to = self._parse_date(line.date_of_service_end or line.date_of_service)
            if dos_to:
                fields[f"sv{idx}_mm_end"] = dos_to.strftime("%m")
                fields[f"sv{idx}_dd_end"] = dos_to.strftime("%d")
                fields[f"sv{idx}_yy_end"] = dos_to.strftime("%Y")
            
            # Place of Service
            fields[f"place{idx}"] = line.place_of_service
            
            # CPT Code and Modifiers
            fields[f"cpt{idx}"] = line.cpt_code
            if len(line.modifiers) > 0:
                fields[f"mod{idx}"] = line.modifiers[0]
            if len(line.modifiers) > 1:
                fields[f"mod{idx}a"] = line.modifiers[1]
            if len(line.modifiers) > 2:
                fields[f"mod{idx}b"] = line.modifiers[2]
            if len(line.modifiers) > 3:
                fields[f"mod{idx}c"] = line.modifiers[3]
            
            # Diagnosis Pointers
            fields[f"diag{idx}"] = "".join(line.diagnosis_pointers[:4])
            
            # Charges and Units
            fields[f"ch{idx}"] = f"{line.charges:.2f}"
            fields[f"day{idx}"] = str(line.units)
        
        # Box 25 - Federal Tax ID
        fields["tax_id"] = getattr(claim.billing_provider, 'tax_id', None) or "123456789"
        fields["ssn"] = 0  # 0=EIN, 1=SSN
        
        # Box 27 - Accept Assignment (0=No, 1=Yes)
        fields["assignment"] = 1 if claim.claim_details.accept_assignment else 0
        
        # Box 28 - Total Charge
        fields["t_charge"] = f"{claim.claim_totals.total_charges:.2f}"
        
        # Box 29 - Amount Paid
        fields["amt_paid"] = f"{claim.claim_totals.amount_paid:.2f}"
        
        # Box 31 - Signature of Physician
        fields["physician_signature"] = "Signature on File"
        fields["physician_date"] = datetime.now().strftime("%m/%d/%Y")
        
        # Box 32 - Service Facility (if different from billing)
        if claim.service_facility:
            fields["fac_name"] = claim.service_facility.name
            fields["fac_street"] = claim.service_facility.address
            fields["fac_location"] = self._format_city_state_zip(
                getattr(claim.service_facility, 'city', None),
                getattr(claim.service_facility, 'state', None),
                getattr(claim.service_facility, 'zip_code', None)
            )
            fields["pin1"] = claim.service_facility.npi
        
        # Box 33 - Billing Provider
        fields["doc_name"] = claim.billing_provider.full_name
        fields["doc_street"] = claim.billing_provider.address or ""
        fields["doc_location"] = self._format_city_state_zip(
            getattr(claim.billing_provider, 'city', None),
            getattr(claim.billing_provider, 'state', None),
            getattr(claim.billing_provider, 'zip_code', None)
        )
        phone = claim.billing_provider.phone or ""
        if phone and len(phone) >= 10:
            fields["doc_phone area"] = phone[:3]
            fields["doc_phone"] = phone[3:]
        fields["pin"] = claim.billing_provider.npi
        fields["grp"] = claim.billing_provider.taxonomy_code or ""
        
        return fields
    
    def _format_patient_name(self, last: str, first: str, middle: str = "") -> str:
        """Format patient name as 'LAST, FIRST, MI'"""
        name = f"{last}, {first}"
        if middle:
            name += f", {middle[0]}" if len(middle) == 1 else f", {middle}"
        return self._truncate(name, 28)
    
    def _parse_date(self, date_str: str):
        """Parse date string to datetime object"""
        if not date_str:
            return None
        try:
            return datetime.fromisoformat(date_str)
        except:
            return None
    
    def _format_date_mmddyyyy(self, date_str: str) -> str:
        """Format date as MMDDYYYY"""
        if not date_str:
            return ""
        try:
            # Assume input is YYYY-MM-DD
            dt = datetime.fromisoformat(date_str)
            return dt.strftime("%m%d%Y")
        except:
            return date_str.replace("-", "").replace("/", "")[:8]
    
    def _format_city_state_zip(self, city: str, state: str, zip_code: str) -> str:
        """Format city, state, zip as single line"""
        parts = []
        if city:
            parts.append(city)
        if state:
            parts.append(state)
        if zip_code:
            parts.append(self._format_zip(zip_code))
        return ", ".join(parts)
    
    def _format_zip(self, zip_code: str) -> str:
        """Format zip code without hyphen"""
        return zip_code.replace("-", "") if zip_code else ""
    
    def _format_cpt_with_modifiers(self, cpt: str, modifiers: list) -> str:
        """Format CPT code with modifiers"""
        result = cpt
        for mod in modifiers[:4]:  # Max 4 modifiers
            result += f" {mod}"
        return result
    
    def _truncate(self, text: str, max_length: int) -> str:
        """Truncate text to max length"""
        return text[:max_length] if text else ""

