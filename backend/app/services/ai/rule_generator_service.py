"""
Rule Generator Service
Uses Vertex AI to generate billing rules for states/payers
"""
from typing import Dict, Any, Optional
from vertexai.preview.generative_models import GenerativeModel
from app.core.ai_core.vertex_client import VertexAIClient
import json
import time
import os


class RuleGeneratorService(VertexAIClient):
    """
    Generate billing rules using Vertex AI (Gemini)
    """
    
    def __init__(self):
        super().__init__()
        # Get model name from environment or use current stable model
        # Vertex AI auto-updated aliases (always point to latest stable):
        # - gemini-2.5-flash (recommended, fast and capable)
        # - gemini-2.5-pro (more capable, slower)
        # - gemini-2.0-flash (stable)
        # See: https://cloud.google.com/vertex-ai/generative-ai/docs/learn/model-versions
        model_name = os.getenv("VERTEX_AI_MODEL_NAME", "gemini-2.0-flash")
        
        # Try to initialize model with current stable models as fallbacks
        fallback_models = [model_name, "gemini-2.0-flash", "gemini-2.0-flash-001", "gemini-2.5-flash"]
        self.model = None
        self.model_name = None
        
        for model in fallback_models:
            try:
                self.model = GenerativeModel(model)
                self.model_name = model
                break
            except Exception:
                continue
        
        if self.model is None:
            raise ValueError(
                f"Could not initialize Vertex AI model. Tried: {', '.join(fallback_models)}. "
                f"Ensure Vertex AI API is enabled at https://console.cloud.google.com/vertex-ai/generative/language "
                f"Note: All gemini-1.0 and gemini-1.5 models are retired. Use gemini-2.0 or gemini-2.5 models."
            )
    
    def generate_state_telehealth_rules(
        self,
        state_code: str,
        custom_prompt: Optional[str],
        user_id: str,
        clinic_id: str
    ) -> Dict[str, Any]:
        """
        Generate telehealth billing rules for a specific state
        
        Args:
            state_code: State abbreviation (TX, CA, etc.)
            custom_prompt: Additional user instructions
            user_id: User ID
            clinic_id: Clinic ID
            
        Returns:
            Generated rule data
        """
        start_time = time.time()
        
        try:
            self._log_ai_request(
                service="rule_generator",
                operation="generate_state_rules",
                user_id=user_id,
                clinic_id=clinic_id,
                metadata={"state": state_code}
            )
            
            # Build prompt
            base_prompt = f"""You are a healthcare billing compliance expert. Generate specific telehealth billing rules for the state of {state_code}.

Research and provide accurate, up-to-date information about:
1. Required modifiers for telehealth services
2. Place of Service (POS) codes
3. Specific requirements for telehealth reimbursement
4. Any restrictions or special considerations

Format your response as a JSON object with this exact structure:
{{
  "modifier": "95",
  "pos_code": "02",
  "requirements": [
    "Requirement 1",
    "Requirement 2",
    "Requirement 3"
  ],
  "source": "Name of official source document or regulation"
}}

State: {state_code}
"""
            
            if custom_prompt:
                base_prompt += f"\n\nAdditional instructions:\n{custom_prompt}"
            
            base_prompt += "\n\nProvide ONLY the JSON object, no additional text."
            
            # Call Vertex AI
            response = self.model.generate_content(base_prompt)
            response_text = response.text.strip()
            
            # Extract JSON from response
            try:
                # Try to find JSON in response
                if "```json" in response_text:
                    json_start = response_text.find("```json") + 7
                    json_end = response_text.find("```", json_start)
                    response_text = response_text[json_start:json_end].strip()
                elif "```" in response_text:
                    json_start = response_text.find("```") + 3
                    json_end = response_text.find("```", json_start)
                    response_text = response_text[json_start:json_end].strip()
                
                parsed_rules = json.loads(response_text)
                
                # Validate structure
                required_fields = ["modifier", "pos_code", "requirements", "source"]
                for field in required_fields:
                    if field not in parsed_rules:
                        raise ValueError(f"Missing required field: {field}")
                
                processing_time = int((time.time() - start_time) * 1000)
                
                result = {
                    "success": True,
                    "rule_data": parsed_rules,
                    "raw_response": response_text,
                    "processing_time_ms": processing_time
                }
                
                self._log_ai_response(
                    service="rule_generator",
                    operation="generate_state_rules",
                    success=True,
                    user_id=user_id,
                    clinic_id=clinic_id,
                    metadata={"processing_time_ms": processing_time}
                )
                
                return result
                
            except json.JSONDecodeError as e:
                raise ValueError(f"Failed to parse AI response as JSON: {str(e)}\nResponse: {response_text}")
            
        except Exception as e:
            # Check for model not found error and provide helpful message
            error_str = str(e).lower()
            if "not found" in error_str or "404" in error_str or "publisher model" in error_str:
                return {
                    "success": False,
                    "error": "Model not enabled",
                    "message": (
                        f"Vertex AI model '{self.model_name}' not accessible. "
                        f"Go to https://console.cloud.google.com/vertex-ai/generative/language and test any Gemini 2.0/2.5 model to enable API access. "
                        f"Note: gemini-1.0/1.5 models are retired."
                    ),
                    "details": {
                        "model_name": self.model_name,
                        "current_models": ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.0-flash"],
                        "error": str(e)
                    }
                }
            return self._handle_vertex_error(
                error=e,
                operation="generate_state_rules",
                context={"state": state_code}
            )
    
    def generate_payer_rules(
        self,
        payer_name: str,
        custom_prompt: Optional[str],
        user_id: str,
        clinic_id: str
    ) -> Dict[str, Any]:
        """
        Generate payer-specific billing rules
        
        Args:
            payer_name: Insurance payer name
            custom_prompt: Additional user instructions
            user_id: User ID
            clinic_id: Clinic ID
            
        Returns:
            Generated rule data
        """
        start_time = time.time()
        
        try:
            self._log_ai_request(
                service="rule_generator",
                operation="generate_payer_rules",
                user_id=user_id,
                clinic_id=clinic_id,
                metadata={"payer": payer_name}
            )
            
            # Build prompt
            base_prompt = f"""You are a healthcare billing compliance expert. Generate specific billing rules for the insurance payer: {payer_name}.

Research and provide accurate, up-to-date information about:
1. CPT codes that require pre-authorization
2. Documentation requirements
3. Required modifiers for different scenarios
4. Any special billing considerations

Format your response as a JSON object with this exact structure:
{{
  "preauth_required": ["90791", "90839"],
  "documentation_requirements": [
    "Requirement 1",
    "Requirement 2"
  ],
  "modifiers": {{
    "telehealth": "95",
    "crisis": "Description or modifier code"
  }},
  "source": "Name of payer manual or policy document"
}}

Payer: {payer_name}
"""
            
            if custom_prompt:
                base_prompt += f"\n\nAdditional instructions:\n{custom_prompt}"
            
            base_prompt += "\n\nProvide ONLY the JSON object, no additional text."
            
            # Call Vertex AI
            response = self.model.generate_content(base_prompt)
            response_text = response.text.strip()
            
            # Extract JSON from response
            try:
                # Try to find JSON in response
                if "```json" in response_text:
                    json_start = response_text.find("```json") + 7
                    json_end = response_text.find("```", json_start)
                    response_text = response_text[json_start:json_end].strip()
                elif "```" in response_text:
                    json_start = response_text.find("```") + 3
                    json_end = response_text.find("```", json_start)
                    response_text = response_text[json_start:json_end].strip()
                
                parsed_rules = json.loads(response_text)
                
                # Validate structure
                required_fields = ["preauth_required", "documentation_requirements", "modifiers", "source"]
                for field in required_fields:
                    if field not in parsed_rules:
                        raise ValueError(f"Missing required field: {field}")
                
                processing_time = int((time.time() - start_time) * 1000)
                
                result = {
                    "success": True,
                    "rule_data": parsed_rules,
                    "raw_response": response_text,
                    "processing_time_ms": processing_time
                }
                
                self._log_ai_response(
                    service="rule_generator",
                    operation="generate_payer_rules",
                    success=True,
                    user_id=user_id,
                    clinic_id=clinic_id,
                    metadata={"processing_time_ms": processing_time}
                )
                
                return result
                
            except json.JSONDecodeError as e:
                raise ValueError(f"Failed to parse AI response as JSON: {str(e)}\nResponse: {response_text}")
            
        except Exception as e:
            # Check for model not found error and provide helpful message
            error_str = str(e).lower()
            if "not found" in error_str or "404" in error_str or "publisher model" in error_str:
                return {
                    "success": False,
                    "error": "Model not enabled",
                    "message": (
                        f"Vertex AI model '{self.model_name}' not accessible. "
                        f"Go to https://console.cloud.google.com/vertex-ai/generative/language and test any Gemini 2.0/2.5 model to enable API access. "
                        f"Note: gemini-1.0/1.5 models are retired."
                    ),
                    "details": {
                        "model_name": self.model_name,
                        "current_models": ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.0-flash"],
                        "error": str(e)
                    }
                }
            return self._handle_vertex_error(
                error=e,
                operation="generate_payer_rules",
                context={"payer": payer_name}
            )

