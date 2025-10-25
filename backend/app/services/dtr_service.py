"""
Documentation Templates & Rules (DTR) Service

Fetches payer questionnaires and pre-populates them with patient/clinical data.
"""
import requests
from typing import Dict, Optional, Tuple
from sqlalchemy.orm import Session
from fhir.resources.questionnaire import Questionnaire
from fhir.resources.questionnaireresponse import QuestionnaireResponse, QuestionnaireResponseItem

from app.models.payer import Payer
from app.models.database_models import Patient as DBPatient, Session as DBSession
from app.fhir.auth.smart_auth import get_payer_auth_client


class DTRService:
    """Documentation Templates & Rules service"""
    
    def __init__(self, db: Session):
        """
        Initialize DTR service
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
    
    def fetch_questionnaire(
        self,
        payer_id: str,
        service_code: str
    ) -> Tuple[Optional[Questionnaire], Optional[str]]:
        """
        Fetch questionnaire from payer DTR endpoint
        
        Args:
            payer_id: Payer ID
            service_code: CPT code for the service
            
        Returns:
            Tuple of (Questionnaire resource, error message)
        """
        # Get payer configuration
        payer = self.db.query(Payer).filter(Payer.id == payer_id).first()
        
        if not payer:
            return None, "Payer not found"
        
        if not payer.supports_workflow("DTR"):
            return None, "Payer does not support DTR workflow"
        
        if not payer.payer_fhir_endpoint_dtr:
            return None, "DTR endpoint not configured"
        
        try:
            # Get authentication
            auth_client = get_payer_auth_client(payer.id)
            headers = {"Accept": "application/fhir+json"}
            
            if auth_client:
                headers.update(auth_client.get_headers())
            
            # Query for Questionnaire
            # Typically: GET [base]/Questionnaire?code=[service-code]
            url = f"{payer.payer_fhir_endpoint_dtr}/Questionnaire"
            params = {"code": service_code}
            
            response = requests.get(
                url,
                params=params,
                headers=headers,
                timeout=30
            )
            
            response.raise_for_status()
            
            # Parse Bundle of Questionnaires and get first
            bundle_data = response.json()
            
            if bundle_data.get("resourceType") == "Bundle":
                entries = bundle_data.get("entry", [])
                if entries:
                    questionnaire_data = entries[0].get("resource")
                    questionnaire = Questionnaire.parse_obj(questionnaire_data)
                    return questionnaire, None
                else:
                    return None, "No questionnaire found for service code"
            elif bundle_data.get("resourceType") == "Questionnaire":
                # Direct Questionnaire response
                questionnaire = Questionnaire.parse_obj(bundle_data)
                return questionnaire, None
            else:
                return None, f"Unexpected resource type: {bundle_data.get('resourceType')}"
                
        except requests.exceptions.RequestException as e:
            return None, f"Network error fetching questionnaire: {str(e)}"
        except Exception as e:
            return None, f"Error parsing questionnaire: {str(e)}"
    
    def prepopulate_questionnaire_response(
        self,
        questionnaire: Questionnaire,
        patient_id: str,
        session_id: Optional[str] = None,
        clinic_id: Optional[str] = None
    ) -> Tuple[Optional[QuestionnaireResponse], Optional[str]]:
        """
        Pre-populate QuestionnaireResponse with patient and clinical data
        
        Args:
            questionnaire: FHIR Questionnaire to respond to
            patient_id: Patient ID
            session_id: Session ID (for clinical data)
            clinic_id: Clinic ID
            
        Returns:
            Tuple of (QuestionnaireResponse, error message)
        """
        # Get patient data
        patient = self.db.query(DBPatient).filter(DBPatient.id == patient_id).first()
        if not patient:
            return None, "Patient not found"
        
        # Get session data if provided
        session = None
        if session_id:
            session = self.db.query(DBSession).filter(DBSession.id == session_id).first()
        
        try:
            # Initialize QuestionnaireResponse
            qr = QuestionnaireResponse(
                questionnaire=questionnaire.url if questionnaire.url else f"Questionnaire/{questionnaire.id}",
                status="in-progress",
                subject={"reference": f"Patient/{patient_id}"},
                item=[]
            )
            
            # Pre-populate items based on questionnaire items
            if questionnaire.item:
                qr.item = self._prepopulate_items(
                    questionnaire.item,
                    patient=patient,
                    session=session
                )
            
            return qr, None
            
        except Exception as e:
            return None, f"Error prepopulating questionnaire: {str(e)}"
    
    def _prepopulate_items(
        self,
        q_items: list,
        patient: DBPatient,
        session: Optional[DBSession] = None
    ) -> list:
        """
        Pre-populate questionnaire items with available data
        
        Args:
            q_items: List of Questionnaire items
            patient: Patient database model
            session: Session database model (optional)
            
        Returns:
            List of QuestionnaireResponse items
        """
        response_items = []
        
        for q_item in q_items:
            # Create response item
            r_item = QuestionnaireResponseItem(
                linkId=q_item.linkId,
                text=q_item.text
            )
            
            # Try to pre-populate based on text/linkId
            link_id_lower = (q_item.linkId or "").lower()
            text_lower = (q_item.text or "").lower()
            
            # Demographics
            if "patient" in text_lower or "name" in link_id_lower:
                if "first" in text_lower or "given" in text_lower:
                    r_item.answer = [{"valueString": patient.first_name}]
                elif "last" in text_lower or "family" in text_lower:
                    r_item.answer = [{"valueString": patient.last_name}]
                elif "birth" in text_lower or "dob" in link_id_lower:
                    r_item.answer = [{"valueDate": patient.date_of_birth}]
                elif "gender" in text_lower or "sex" in text_lower:
                    r_item.answer = [{"valueString": patient.gender}]
            
            # Clinical data (if session provided)
            if session:
                if "diagnosis" in text_lower or "icd" in link_id_lower:
                    # For now, leave raw - AI layer will process later
                    if session.icd_codes:
                        r_item.answer = [{"valueString": str(session.icd_codes)}]
                    elif session.diagnosis:
                        r_item.answer = [{"valueString": session.diagnosis}]
                
                elif "assessment" in text_lower or "clinical" in text_lower:
                    # Raw text - AI layer will process
                    if session.assessment:
                        r_item.answer = [{"valueString": session.assessment}]
                
                elif "treatment" in text_lower or "plan" in link_id_lower:
                    # Raw text - AI layer will process
                    if session.treatment_plan:
                        r_item.answer = [{"valueString": session.treatment_plan}]
            
            # Handle nested items recursively
            if q_item.item:
                r_item.item = self._prepopulate_items(q_item.item, patient, session)
            
            response_items.append(r_item)
        
        return response_items

