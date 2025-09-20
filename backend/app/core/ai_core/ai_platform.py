"""
AI Platform - Core AI platform for managing AI operations
"""
from typing import Dict, Any, List, Optional
import google.generativeai as genai
import os
from .ai_interface import AIInterface
from .data_anonymizer import DataAnonymizer


class AIPlatform(AIInterface):
    """
    Core AI platform using Google Gemini
    """
    
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.anonymizer = DataAnonymizer()
    
    async def extract_medical_codes(self, clinical_notes: str) -> Dict[str, List[str]]:
        """
        Extract medical codes from clinical notes using Gemini
        """
        # Anonymize the clinical notes
        anonymized_notes = self.anonymizer.anonymize_text(clinical_notes)
        
        prompt = f"""
        Analyze the following clinical notes and extract relevant medical codes.
        Return ONLY a JSON object with the following structure:
        {{
            "cpt_codes": ["code1", "code2"],
            "dsm_codes": ["code1", "code2"],
            "icd_codes": ["code1", "code2"]
        }}
        
        Clinical Notes:
        {anonymized_notes}
        
        Focus on:
        - CPT codes for psychotherapy sessions (90834, 90837, 90847, etc.)
        - DSM-5 codes for mental health diagnoses
        - ICD-10 codes for billing purposes
        
        Return only the JSON object, no additional text.
        """
        
        try:
            response = self.model.generate_content(prompt)
            # Parse the JSON response
            import json
            result = json.loads(response.text.strip())
            return result
        except Exception as e:
            print(f"Error extracting medical codes: {e}")
            return {"cpt_codes": [], "dsm_codes": [], "icd_codes": []}
    
    async def suggest_modifiers(self, session_data: Dict[str, Any]) -> List[str]:
        """
        Suggest medical modifiers based on session data
        """
        # Anonymize session data
        anonymized_data = self.anonymizer.anonymize_session_data(session_data)
        
        prompt = f"""
        Based on the following session data, suggest appropriate medical modifiers.
        Return ONLY a JSON array of modifier codes.
        
        Session Data:
        {anonymized_data}
        
        Common modifiers to consider:
        - 95: Telehealth services
        - 25: Significant, separately identifiable evaluation and management service
        - 59: Distinct procedural service
        - GT: Via interactive audio and video telecommunications systems
        
        Return only the JSON array, no additional text.
        """
        
        try:
            response = self.model.generate_content(prompt)
            import json
            result = json.loads(response.text.strip())
            return result if isinstance(result, list) else []
        except Exception as e:
            print(f"Error suggesting modifiers: {e}")
            return []
    
    async def analyze_pre_auth_requirements(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze pre-authorization requirements for a patient
        """
        # Anonymize patient data
        anonymized_data = self.anonymizer.anonymize_patient_data(patient_data)
        
        prompt = f"""
        Analyze the following patient data and determine pre-authorization requirements.
        Return ONLY a JSON object with the following structure:
        {{
            "requires_pre_auth": true/false,
            "service_types": ["type1", "type2"],
            "estimated_sessions": number,
            "notes": "explanation"
        }}
        
        Patient Data:
        {anonymized_data}
        
        Consider:
        - Insurance type and coverage
        - State regulations
        - Service type requirements
        - Session frequency limits
        
        Return only the JSON object, no additional text.
        """
        
        try:
            response = self.model.generate_content(prompt)
            import json
            result = json.loads(response.text.strip())
            return result
        except Exception as e:
            print(f"Error analyzing pre-auth requirements: {e}")
            return {
                "requires_pre_auth": False,
                "service_types": [],
                "estimated_sessions": 0,
                "notes": "Error analyzing requirements"
            }
    
    async def extract_state_rules(self, state: str, website_url: str) -> Dict[str, Any]:
        """
        Extract state-specific rules from a website
        """
        prompt = f"""
        Extract state-specific medical billing rules and codes for {state} from the following website.
        Return ONLY a JSON object with the following structure:
        {{
            "state": "{state}",
            "telehealth_rules": {{"allowed": true/false, "modifiers": ["95", "GT"]}},
            "session_limits": {{"max_per_month": number, "max_per_year": number}},
            "required_codes": ["code1", "code2"],
            "special_requirements": ["requirement1", "requirement2"]
        }}
        
        Website URL: {website_url}
        
        Focus on:
        - Telehealth service requirements
        - Session limits and restrictions
        - Required modifiers and codes
        - Special documentation requirements
        
        Return only the JSON object, no additional text.
        """
        
        try:
            response = self.model.generate_content(prompt)
            import json
            result = json.loads(response.text.strip())
            return result
        except Exception as e:
            print(f"Error extracting state rules: {e}")
            return {
                "state": state,
                "telehealth_rules": {"allowed": True, "modifiers": []},
                "session_limits": {"max_per_month": 0, "max_per_year": 0},
                "required_codes": [],
                "special_requirements": []
            }
    
    async def validate_claim_compliance(self, claim_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate claim compliance with state and payer rules
        """
        # Anonymize claim data
        anonymized_data = self.anonymizer.anonymize_session_data(claim_data)
        
        prompt = f"""
        Validate the following claim data for compliance with medical billing rules.
        Return ONLY a JSON object with the following structure:
        {{
            "is_compliant": true/false,
            "issues": ["issue1", "issue2"],
            "suggestions": ["suggestion1", "suggestion2"],
            "missing_codes": ["code1", "code2"],
            "invalid_codes": ["code1", "code2"]
        }}
        
        Claim Data:
        {anonymized_data}
        
        Check for:
        - Correct CPT code usage
        - Appropriate modifiers
        - State-specific requirements
        - Payer-specific rules
        - Documentation completeness
        
        Return only the JSON object, no additional text.
        """
        
        try:
            response = self.model.generate_content(prompt)
            import json
            result = json.loads(response.text.strip())
            return result
        except Exception as e:
            print(f"Error validating claim compliance: {e}")
            return {
                "is_compliant": False,
                "issues": ["Error validating claim"],
                "suggestions": [],
                "missing_codes": [],
                "invalid_codes": []
            }
