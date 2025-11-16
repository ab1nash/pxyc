"""
Medical Code Update Service
Uses Vertex AI to search for DSM-5 and ICD-10-CM code updates
"""
import time
from typing import Dict, Any, List, Optional
from app.services.ai.vertex_ai_client import VertexAIClient


class MedicalCodeUpdateService(VertexAIClient):
    """Service for fetching medical code updates using Vertex AI"""

    def __init__(self):
        super().__init__(service_name="medical_code_updates")

    def fetch_code_updates(
        self, clinic_id: str, user_id: str, year: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Fetch latest DSM-5 and ICD-10-CM code updates
        
        Args:
            clinic_id: Clinic ID for tracking
            user_id: User ID for tracking
            year: Specific year to check (defaults to current year)
            
        Returns:
            Dictionary containing new codes, deprecated codes, and changes
        """
        start_time = time.time()

        # Determine the year to check
        if year is None:
            from datetime import datetime
            year = datetime.now().year

        # Create a focused prompt for Vertex AI
        prompt = self._create_update_prompt(year)

        # Call Vertex AI
        response = self.generate_content(prompt)

        # Parse the response
        result = self._parse_response(response)

        # Calculate processing time
        processing_time_ms = int((time.time() - start_time) * 1000)
        result["processing_time_ms"] = processing_time_ms

        # Track usage
        self.track_usage(
            clinic_id=clinic_id,
            user_id=user_id,
            prompt_tokens=len(prompt.split()),
            completion_tokens=len(response.split()) if isinstance(response, str) else 0,
            total_cost=0.0,  # Will be calculated by parent class
            metadata={
                "year": year,
                "new_codes_count": len(result.get("new_codes", [])),
                "deprecated_codes_count": len(result.get("deprecated_codes", [])),
                "changed_codes_count": len(result.get("changed_codes", [])),
            },
        )

        return result

    def _create_update_prompt(self, year: int) -> str:
        """Create a focused prompt for searching code updates"""
        return f"""You are a medical billing coding expert. Search for significant DSM-5 and ICD-10-CM code updates 
for behavioral health billing in {year}.

Focus on:
1. NEW CODES added to ICD-10-CM (effective October 1, {year})
2. DEPRECATED codes that are no longer valid
3. SIGNIFICANT CHANGES to existing codes (description changes, requirement changes)

Specifically focus on behavioral health codes:
- DSM-5 codes
- ICD-10-CM codes in F-series (Mental, Behavioral and Neurodevelopmental disorders)
- Common behavioral health diagnoses (depression, anxiety, PTSD, ADHD, etc.)

For each update, provide:
- Code (e.g., F33.1, F41.1)
- Code type (ICD-10-CM or DSM-5)
- Description
- Category (e.g., "Depressive Disorders", "Anxiety Disorders")
- Change type (new, deprecated, modified)
- For deprecated: replacement code if available
- For modified: what changed

Format your response as a structured JSON with these sections:
{{
  "year": {year},
  "update_date": "October 1, {year}",
  "new_codes": [
    {{
      "code": "F06.71",
      "code_type": "ICD-10-CM",
      "description": "Anxiety disorder due to known physiological condition",
      "category": "Anxiety Disorders"
    }}
  ],
  "deprecated_codes": [
    {{
      "code": "F32.89",
      "code_type": "ICD-10-CM",
      "description": "Other specified depressive episodes",
      "replacement": "F32.8"
    }}
  ],
  "changed_codes": [
    {{
      "code": "F41.1",
      "code_type": "ICD-10-CM",
      "description": "Generalized anxiety disorder",
      "change_description": "Updated clinical criteria"
    }}
  ],
  "summary": "Brief summary of major changes for {year}"
}}

Return ONLY valid JSON. Do not include markdown formatting or explanations outside the JSON.
"""

    def _parse_response(self, response: str) -> Dict[str, Any]:
        """Parse the AI response into structured data"""
        import json
        import re

        try:
            # Try to extract JSON from the response
            # Remove markdown code blocks if present
            json_str = response.strip()
            if json_str.startswith("```"):
                # Extract content between code blocks
                match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", json_str, re.DOTALL)
                if match:
                    json_str = match.group(1)
                else:
                    # Try to find JSON between the first { and last }
                    start = json_str.find("{")
                    end = json_str.rfind("}")
                    if start != -1 and end != -1:
                        json_str = json_str[start : end + 1]

            # Parse JSON
            data = json.loads(json_str)

            # Ensure required fields exist
            result = {
                "year": data.get("year", None),
                "update_date": data.get("update_date", ""),
                "new_codes": data.get("new_codes", []),
                "deprecated_codes": data.get("deprecated_codes", []),
                "changed_codes": data.get("changed_codes", []),
                "summary": data.get("summary", "No significant updates found"),
            }

            return result

        except json.JSONDecodeError as e:
            # If parsing fails, return a fallback structure
            return {
                "year": None,
                "update_date": "",
                "new_codes": [],
                "deprecated_codes": [],
                "changed_codes": [],
                "summary": f"Unable to parse response from AI: {str(e)}. Raw response available for review.",
                "raw_response": response[:500],  # Include first 500 chars for debugging
            }
        except Exception as e:
            return {
                "year": None,
                "update_date": "",
                "new_codes": [],
                "deprecated_codes": [],
                "changed_codes": [],
                "summary": f"Error processing code updates: {str(e)}",
            }

    def search_specific_code(self, code: str, clinic_id: str, user_id: str) -> Dict[str, Any]:
        """
        Search for updates about a specific code
        
        Args:
            code: The specific code to search for (e.g., "F33.1")
            clinic_id: Clinic ID for tracking
            user_id: User ID for tracking
            
        Returns:
            Dictionary with code information and any updates
        """
        start_time = time.time()

        prompt = f"""You are a medical billing coding expert. Search for information about the following code: {code}

Provide:
1. Current status (active, deprecated, modified)
2. Full description
3. Code type (ICD-10-CM or DSM-5)
4. Category
5. Any recent changes or updates
6. If deprecated, the replacement code
7. Common billing scenarios and requirements

Format as JSON:
{{
  "code": "{code}",
  "status": "active|deprecated|modified",
  "code_type": "ICD-10-CM or DSM-5",
  "description": "Full description",
  "category": "Category name",
  "last_updated": "Date if known",
  "changes": ["List of recent changes"],
  "replacement_code": "If deprecated",
  "billing_notes": "Important billing information"
}}

Return ONLY valid JSON.
"""

        response = self.generate_content(prompt)
        result = self._parse_specific_code_response(response, code)

        processing_time_ms = int((time.time() - start_time) * 1000)
        result["processing_time_ms"] = processing_time_ms

        self.track_usage(
            clinic_id=clinic_id,
            user_id=user_id,
            prompt_tokens=len(prompt.split()),
            completion_tokens=len(response.split()) if isinstance(response, str) else 0,
            total_cost=0.0,
            metadata={"code": code, "status": result.get("status", "unknown")},
        )

        return result

    def _parse_specific_code_response(self, response: str, code: str) -> Dict[str, Any]:
        """Parse response for specific code search"""
        import json
        import re

        try:
            json_str = response.strip()
            if json_str.startswith("```"):
                match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", json_str, re.DOTALL)
                if match:
                    json_str = match.group(1)
                else:
                    start = json_str.find("{")
                    end = json_str.rfind("}")
                    if start != -1 and end != -1:
                        json_str = json_str[start : end + 1]

            data = json.loads(json_str)
            return data

        except Exception as e:
            return {
                "code": code,
                "status": "unknown",
                "error": f"Failed to parse response: {str(e)}",
                "raw_response": response[:500],
            }

