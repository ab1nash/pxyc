"""
Medical Code Update Service
Uses Vertex AI to search for DSM-5 and ICD-10-CM code updates
"""
import time
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from app.core.ai_core.vertex_client import VertexAIClient
from app.models.database_models import CodeType


class MedicalCodeUpdateService(VertexAIClient):
    """Service for fetching medical code updates using Vertex AI"""

    def __init__(self):
        super().__init__(service_name="medical_code_updates")

    def fetch_code_updates(
        self,
        clinic_id: str,
        user_id: str,
        year: Optional[int] = None,
        state: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Fetch latest DSM-5 and ICD-10-CM code updates

        Args:
            clinic_id: Clinic ID for tracking
            user_id: User ID for tracking
            year: Specific year to check (defaults to current year)
            state: State code (e.g., "CA", "NY") for state-specific codes

        Returns:
            Dictionary containing new codes, deprecated codes, and changes
        """
        start_time = time.time()

        # Determine the year to check
        if year is None:
            from datetime import datetime
            year = datetime.now().year

        # Create a focused prompt for Vertex AI
        prompt = self._create_update_prompt(year, state)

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
                "state": state,
                "new_codes_count": len(result.get("new_codes", [])),
                "deprecated_codes_count": len(result.get("deprecated_codes", [])),
                "changed_codes_count": len(result.get("changed_codes", [])),
            },
        )

        return result

    def _create_update_prompt(self, year: int, state: Optional[str] = None) -> str:
        """Create a focused prompt for searching code updates"""
        state_section = ""
        if state:
            state_section = f"""

STATE-SPECIFIC REQUIREMENTS:
Also search for state-specific requirements or variations for {state}:
- State Medicaid billing requirements for ICD-10-CM codes
- State-specific code usage guidelines
- Regional diagnosis code preferences
- State-mandated reporting requirements

For state-specific codes, include a "state" field with the 2-letter state code, 
and "is_state_specific" field set to true.
"""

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
{state_section}
For each update, provide:
- Code (e.g., F33.1, F41.1)
- Code type (ICD-10-CM or DSM-5)
- Description
- Category (e.g., "Depressive Disorders", "Anxiety Disorders")
- Change type (new, deprecated, modified)
- State (2-letter code, only if state-specific)
- is_state_specific (true/false)
- For deprecated: replacement code if available
- For modified: what changed

Format your response as a structured JSON with these sections:
{{
  "year": {year},
  "update_date": "October 1, {year}",
  "state": "{state if state else 'ALL'}",
  "new_codes": [
    {{
      "code": "F06.71",
      "code_type": "ICD-10-CM",
      "description": "Anxiety disorder due to known physiological condition",
      "category": "Anxiety Disorders",
      "state": null,
      "is_state_specific": false
    }}
  ],
  "deprecated_codes": [
    {{
      "code": "F32.89",
      "code_type": "ICD-10-CM",
      "description": "Other specified depressive episodes",
      "replacement": "F32.8",
      "state": null,
      "is_state_specific": false
    }}
  ],
  "changed_codes": [
    {{
      "code": "F41.1",
      "code_type": "ICD-10-CM",
      "description": "Generalized anxiety disorder",
      "change_description": "Updated clinical criteria",
      "state": null,
      "is_state_specific": false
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

    def store_code_updates(
        self, db: Session, clinic_id: str, code_updates: Dict[str, Any]
    ) -> Dict[str, int]:
        """
        Store fetched code updates into the medical_codes table

        Args:
            db: Database session
            clinic_id: Clinic ID
            code_updates: Dictionary from fetch_code_updates()

        Returns:
            Dictionary with counts of stored codes
        """
        from app.repositories.medical_code_repository import MedicalCodeRepository

        repo = MedicalCodeRepository(db)
        counts = {
            "new_codes_stored": 0,
            "deprecated_codes_marked": 0,
            "changed_codes_updated": 0,
            "skipped": 0,
            "errors": 0,
        }

        # Process new codes
        for code_data in code_updates.get("new_codes", []):
            try:
                code_type_str = code_data.get("code_type", "").upper()
                if "ICD" in code_type_str:
                    code_type = CodeType.ICD
                elif "DSM" in code_type_str:
                    code_type = CodeType.DSM
                else:
                    counts["skipped"] += 1
                    continue

                # Check if code already exists
                existing = repo.get_code_by_code(
                    clinic_id=clinic_id, code=code_data["code"], code_type=code_type
                )

                if existing:
                    counts["skipped"] += 1
                    continue

                # Create new code
                new_code_dict = {
                    "clinic_id": clinic_id,
                    "code": code_data["code"],
                    "code_type": code_type,
                    "description": code_data.get("description", ""),
                    "category": code_data.get("category"),
                    "state": code_data.get("state"),
                    "is_state_specific": code_data.get("is_state_specific", False),
                    "is_active": True,
                }

                repo.create(new_code_dict)
                counts["new_codes_stored"] += 1

            except Exception as e:
                print(f"Error storing new code {code_data.get('code')}: {e}")
                counts["errors"] += 1

        # Process deprecated codes - mark them as inactive
        for code_data in code_updates.get("deprecated_codes", []):
            try:
                code_type_str = code_data.get("code_type", "").upper()
                if "ICD" in code_type_str:
                    code_type = CodeType.ICD
                elif "DSM" in code_type_str:
                    code_type = CodeType.DSM
                else:
                    counts["skipped"] += 1
                    continue

                # Find and deactivate the code
                existing = repo.get_code_by_code(
                    clinic_id=clinic_id, code=code_data["code"], code_type=code_type
                )

                if existing:
                    repo.update(
                        code_id=existing.id,
                        clinic_id=clinic_id,
                        update_data={"is_active": False},
                    )
                    counts["deprecated_codes_marked"] += 1
                else:
                    counts["skipped"] += 1

            except Exception as e:
                print(f"Error marking code {code_data.get('code')} as deprecated: {e}")
                counts["errors"] += 1

        # Process changed codes - update descriptions
        for code_data in code_updates.get("changed_codes", []):
            try:
                code_type_str = code_data.get("code_type", "").upper()
                if "ICD" in code_type_str:
                    code_type = CodeType.ICD
                elif "DSM" in code_type_str:
                    code_type = CodeType.DSM
                else:
                    counts["skipped"] += 1
                    continue

                # Find and update the code
                existing = repo.get_code_by_code(
                    clinic_id=clinic_id, code=code_data["code"], code_type=code_type
                )

                if existing:
                    update_data = {}
                    if "description" in code_data:
                        update_data["description"] = code_data["description"]
                    if "category" in code_data:
                        update_data["category"] = code_data["category"]

                    if update_data:
                        repo.update(
                            code_id=existing.id,
                            clinic_id=clinic_id,
                            update_data=update_data,
                        )
                        counts["changed_codes_updated"] += 1
                else:
                    counts["skipped"] += 1

            except Exception as e:
                print(f"Error updating code {code_data.get('code')}: {e}")
                counts["errors"] += 1

        db.commit()
        return counts
