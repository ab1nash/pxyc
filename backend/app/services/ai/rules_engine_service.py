"""
Geo-Aware Rules Engine Service
RAG-based billing compliance checker
Per AI-Tech Spec Section V
"""
from typing import Dict, Any, List, Optional
from app.core.ai_core.vertex_client import VertexAIClient
from google.cloud import aiplatform
from vertexai.preview.generative_models import GenerativeModel
import time


class RulesEngineService(VertexAIClient):
    """
    Geo-aware rules engine using RAG for billing compliance
    
    Features:
    - State-specific telehealth rules
    - Payer-specific requirements
    - Modifier recommendations
    - Place of Service (POS) validation
    """
    
    # Hardcoded rules for MVP (will be replaced by Vertex AI Search RAG)
    RULES_DATABASE = {
        "telehealth": {
            "TX": {
                "modifier": "95",
                "pos_code": "02",
                "requirements": [
                    "Must use HIPAA-compliant video platform",
                    "Audio-only not reimbursable for therapy",
                    "Originating site fee may apply"
                ],
                "source": "Texas Medicaid Provider Procedures Manual"
            },
            "CA": {
                "modifier": "95",
                "pos_code": "02",
                "requirements": [
                    "Synchronous video required",
                    "Patient consent must be documented",
                    "Parity with in-person reimbursement"
                ],
                "source": "CA DHCS Telehealth Guidelines"
            },
            "default": {
                "modifier": "95",
                "pos_code": "02",
                "requirements": [
                    "Use modifier 95 for telehealth services",
                    "Use POS code 02 for telehealth location",
                    "Ensure HIPAA-compliant platform"
                ],
                "source": "CMS Telehealth Guidance"
            }
        },
        "payer_specific": {
            "Aetna": {
                "preauth_required": ["90839"],  # Crisis intervention
                "documentation_requirements": [
                    "Time-based codes require start/end time documentation",
                    "Diagnosis must support medical necessity"
                ],
                "modifiers": {
                    "telehealth": "95",
                    "crisis": "Typically not required for 90839"
                }
            },
            "UnitedHealthcare": {
                "preauth_required": ["90791", "90839"],
                "documentation_requirements": [
                    "Progress note must reference treatment plan",
                    "Document clinical necessity for crisis codes"
                ],
                "modifiers": {
                    "telehealth": "95"
                }
            }
        }
    }
    
    def __init__(self):
        super().__init__()
        # In production, initialize Vertex AI Search client here
        # self.search_client = aiplatform.MatchingEngineIndex(...)
    
    def check_compliance(
        self,
        cpt_code: str,
        patient_state: str,
        payer_name: Optional[str],
        is_telehealth: bool,
        user_id: str,
        clinic_id: str,
        additional_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Check billing compliance and provide guidance
        
        Args:
            cpt_code: The CPT code being billed
            patient_state: Patient's state (for state-specific rules)
            payer_name: Insurance payer name
            is_telehealth: Whether service was telehealth
            user_id: Provider ID
            clinic_id: Clinic ID
            additional_context: Additional context (diagnosis, etc.)
            
        Returns:
            Compliance check results with recommendations
        """
        start_time = time.time()
        
        try:
            self._log_ai_request(
                service="rules_engine",
                operation="check_compliance",
                user_id=user_id,
                clinic_id=clinic_id,
                metadata={
                    "cpt_code": cpt_code,
                    "state": patient_state,
                    "payer": payer_name
                }
            )
            
            alerts = []
            recommendations = []
            required_modifiers = []
            required_pos = None
            
            # Check telehealth rules
            if is_telehealth:
                telehealth_rules = self._get_telehealth_rules(patient_state)
                
                required_modifiers.append(telehealth_rules["modifier"])
                required_pos = telehealth_rules["pos_code"]
                
                alerts.append({
                    "level": "info",
                    "message": f"Telehealth service in {patient_state}",
                    "details": telehealth_rules["requirements"]
                })
                
                recommendations.append(
                    f"Add modifier {telehealth_rules['modifier']} for telehealth"
                )
                recommendations.append(
                    f"Use Place of Service code {telehealth_rules['pos_code']}"
                )
            
            # Check payer-specific rules
            if payer_name:
                payer_rules = self._get_payer_rules(payer_name, cpt_code)
                
                if payer_rules.get("preauth_required") and cpt_code in payer_rules["preauth_required"]:
                    alerts.append({
                        "level": "warning",
                        "message": f"Pre-authorization may be required for {cpt_code} with {payer_name}",
                        "details": ["Verify authorization before submitting claim"]
                    })
                
                if payer_rules.get("documentation_requirements"):
                    alerts.append({
                        "level": "info",
                        "message": "Payer-specific documentation requirements",
                        "details": payer_rules["documentation_requirements"]
                    })
            
            # Check for common billing errors
            validation_alerts = self._validate_common_issues(cpt_code, additional_context)
            alerts.extend(validation_alerts)
            
            processing_time = int((time.time() - start_time) * 1000)
            
            result = {
                "success": True,
                "compliant": len([a for a in alerts if a["level"] == "error"]) == 0,
                "alerts": alerts,
                "recommendations": recommendations,
                "required_modifiers": required_modifiers,
                "required_pos_code": required_pos,
                "processing_time_ms": processing_time
            }
            
            self._log_ai_response(
                service="rules_engine",
                operation="check_compliance",
                success=True,
                user_id=user_id,
                clinic_id=clinic_id,
                metadata={
                    "alerts_count": len(alerts),
                    "processing_time_ms": processing_time
                }
            )
            
            return result
            
        except Exception as e:
            return self._handle_vertex_error(
                error=e,
                operation="check_compliance",
                context={
                    "cpt_code": cpt_code,
                    "state": patient_state,
                    "payer": payer_name
                }
            )
    
    def _get_telehealth_rules(self, state: str) -> Dict[str, Any]:
        """Get state-specific telehealth rules"""
        return self.RULES_DATABASE["telehealth"].get(
            state,
            self.RULES_DATABASE["telehealth"]["default"]
        )
    
    def _get_payer_rules(self, payer_name: str, cpt_code: str) -> Dict[str, Any]:
        """Get payer-specific rules"""
        # Normalize payer name
        payer_key = None
        for key in self.RULES_DATABASE["payer_specific"].keys():
            if key.lower() in payer_name.lower():
                payer_key = key
                break
        
        if payer_key:
            return self.RULES_DATABASE["payer_specific"][payer_key]
        
        return {}
    
    def _validate_common_issues(
        self,
        cpt_code: str,
        context: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Check for common billing mistakes"""
        alerts = []
        
        # Time-based code without duration
        if cpt_code in ["90832", "90834", "90837"]:
            if not context or not context.get("duration_minutes"):
                alerts.append({
                    "level": "warning",
                    "message": "Time-based CPT code requires documented duration",
                    "details": ["Ensure start and end time are documented in clinical note"]
                })
        
        # Interactive complexity without justification
        if context and context.get("has_90785"):
            alerts.append({
                "level": "info",
                "message": "Interactive complexity (90785) add-on code used",
                "details": [
                    "Ensure documentation supports interactive complexity",
                    "Examples: Family member present, communication barriers, acute distress"
                ]
            })
        
        return alerts
    
    def query_rules(
        self,
        query: str,
        user_id: str,
        clinic_id: str
    ) -> Dict[str, Any]:
        """
        Natural language query to rules knowledge base
        Uses RAG to retrieve relevant policy information
        
        Args:
            query: Natural language question
            user_id: Provider ID
            clinic_id: Clinic ID
            
        Returns:
            Answer with source citations
        """
        # In production, this would:
        # 1. Query Vertex AI Search knowledge base
        # 2. Retrieve relevant policy snippets
        # 3. Use Gemini to synthesize answer
        # 4. Return answer with source citations
        
        # MVP: Simple keyword matching
        query_lower = query.lower()
        
        if "telehealth" in query_lower and "texas" in query_lower:
            rules = self._get_telehealth_rules("TX")
            return {
                "success": True,
                "answer": f"For telehealth in Texas: {'; '.join(rules['requirements'])}",
                "sources": [rules["source"]],
                "confidence": 0.85
            }
        
        return {
            "success": True,
            "answer": "For specific billing questions, please consult your payer's provider manual or contact your billing specialist.",
            "sources": ["General guidance"],
            "confidence": 0.50
        }

