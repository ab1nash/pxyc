"""
Prior Authorization Support (PAS) Service
Implements Da Vinci PAS workflow per FHIR IG
"""
import requests
import json
from typing import Dict, Optional, Tuple
from datetime import datetime, date
from sqlalchemy.orm import Session
from fhir.resources.bundle import Bundle
from fhir.resources.claim import Claim
from fhir.resources.claimresponse import ClaimResponse
from fhir.resources.operationoutcome import OperationOutcome

from app.models.prior_authorization import PriorAuthorization
from app.models.payer import Payer
from app.fhir.auth.smart_auth import get_payer_auth_client
from app.fhir.builders.bundle_builder import PASBundleBuilder


class DateTimeEncoder(json.JSONEncoder):
    """JSON encoder that handles datetime objects"""
    def default(self, obj):
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        return super().default(obj)


class PASService:
    """
    Service layer for Prior Authorization Support (PAS) operations
    
    Handles:
    - PA request submission ($submit operation)
    - PA status inquiry ($inquire operation)
    - Error handling (technical + business)
    - Response parsing and storage
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def submit_pa_request(
        self,
        patient_id: str,
        appointment_id: str,
        payer_id: str,
        service_codes: list,
        diagnosis_codes: list,
        questionnaire_response: Optional[Dict] = None
    ) -> Tuple[PriorAuthorization, Optional[str]]:
        """
        Submit Prior Authorization request to payer
        
        Per CMS-0057-F: Required by 2027 for automated PA
        
        Args:
            patient_id: Internal patient ID
            appointment_id: Appointment requiring PA
            payer_id: Payer/insurance ID
            service_codes: CPT codes for services
            diagnosis_codes: ICD-10 diagnosis codes
            questionnaire_response: Optional DTR QuestionnaireResponse
            
        Returns:
            Tuple of (PriorAuthorization record, error_message)
            error_message is None on success
            
        Workflow:
        1. Build PAS Bundle (Patient, Practitioner, Claim, etc.)
        2. Authenticate with payer
        3. POST to $submit operation
        4. Parse response (ClaimResponse or OperationOutcome)
        5. Store result in database
        """
        # Create PA record in "draft" status
        pa = PriorAuthorization(
            patient_id=patient_id,
            appointment_id=appointment_id,
            payer_id=payer_id,
            clinic_id='default_clinic',  # TODO: Get from session context
            status='draft'
        )
        self.db.add(pa)
        self.db.flush()  # Get PA ID
        
        try:
            # Step 1: Build PAS Request Bundle
            bundle_builder = PASBundleBuilder(self.db)
            request_bundle = bundle_builder.build_pa_request(
                patient_id=patient_id,
                appointment_id=appointment_id,
                payer_id=payer_id,
                service_codes=service_codes,
                diagnosis_codes=diagnosis_codes,
                questionnaire_response=questionnaire_response
            )
            
            # Store request bundle (use fhir.resources' built-in JSON serialization)
            # Convert to dict and then re-serialize with our encoder
            bundle_dict = request_bundle.dict()
            pa.fhir_request_bundle = json.loads(json.dumps(bundle_dict, cls=DateTimeEncoder))
            
            # Step 2: Get payer configuration
            payer = self.db.query(Payer).filter(Payer.id == payer_id).first()
            if not payer or not payer.payer_fhir_endpoint_pas:
                return pa, "Payer PAS endpoint not configured"
            
            # Step 3: Authenticate and submit
            auth_client = get_payer_auth_client(payer.id)
            
            # Use auth headers if client exists, otherwise just FHIR content-type
            if auth_client:
                headers = auth_client.get_headers()
            else:
                headers = {'Content-Type': 'application/fhir+json'}
            
            # Send bundle as JSON with proper datetime handling
            # First serialize the bundle dict with datetime conversion
            bundle_dict = request_bundle.dict()
            
            # The requests library with json parameter will handle serialization,
            # but we need to ensure datetime objects are converted to strings first
            bundle_json = json.dumps(bundle_dict, cls=DateTimeEncoder)
            bundle_dict_clean = json.loads(bundle_json)
            
            response = requests.post(
                f"{payer.payer_fhir_endpoint_pas}/Claim/$submit",
                json=bundle_dict_clean,  # Now safe for JSON serialization
                headers=headers,
                timeout=60
            )
            
            # Step 4: Parse response
            if response.status_code in [200, 201]:
                # Success - parse ClaimResponse (200 OK or 201 Created)
                response_bundle = Bundle.parse_obj(response.json())
                claim_response = self._extract_claim_response(response_bundle)
                
                if claim_response:
                    bundle_dict = response_bundle.dict()
                    pa.fhir_response_bundle = json.loads(json.dumps(bundle_dict, cls=DateTimeEncoder))
                    
                    # Check outcome
                    if claim_response.outcome == 'complete':
                        # Approved
                        pa.status = 'approved'
                        pa.authorization_number = claim_response.preAuthRef
                        if claim_response.preAuthPeriod:
                            pa.end_date = claim_response.preAuthPeriod.end
                        return pa, None
                        
                    elif claim_response.outcome == 'queued':
                        # Pended - requires follow-up
                        pa.status = 'pended'
                        pa.payer_request_id = claim_response.id
                        return pa, "PA request pended - awaiting payer review"
                        
                    elif claim_response.outcome == 'error':
                        # Business error (e.g., patient not eligible)
                        pa.status = 'denied'
                        pa.denial_reason = self._extract_errors(claim_response)
                        return pa, pa.denial_reason
                
            elif response.status_code >= 400:
                # Technical error - parse OperationOutcome
                try:
                    outcome = OperationOutcome.parse_obj(response.json())
                    error_msg = self._parse_operation_outcome(outcome)
                except:
                    error_msg = f"HTTP {response.status_code}: {response.text}"
                
                pa.status = 'error'
                pa.denial_reason = error_msg
                return pa, error_msg
            
            # Unexpected response
            pa.status = 'error'
            pa.denial_reason = f"Unexpected response: {response.status_code}"
            return pa, pa.denial_reason
            
        except requests.RequestException as e:
            # Network error
            pa.status = 'error'
            pa.denial_reason = f"Network error: {str(e)}"
            return pa, pa.denial_reason
            
        except Exception as e:
            # Other error
            pa.status = 'error'
            pa.denial_reason = f"Error: {str(e)}"
            return pa, pa.denial_reason
        
        finally:
            self.db.commit()
    
    def check_pa_status(self, pa_id: str) -> Tuple[PriorAuthorization, Optional[str]]:
        """
        Query status of pended PA using $inquire operation
        
        Args:
            pa_id: PriorAuthorization record ID
            
        Returns:
            Tuple of (updated PA record, error_message)
        """
        pa = self.db.query(PriorAuthorization).filter(PriorAuthorization.id == pa_id).first()
        if not pa:
            return None, "PA record not found"
        
        if pa.status != 'pended':
            return pa, None  # No need to check non-pended PAs
        
        try:
            # Build inquiry bundle
            payer = self.db.query(Payer).filter(Payer.id == pa.payer_id).first()
            auth_client = get_payer_auth_client(payer.id)
            headers = auth_client.get_headers()
            
            # Create inquiry claim
            inquiry_bundle = self._build_inquiry_bundle(pa)
            
            response = requests.post(
                f"{payer.payer_fhir_endpoint_pas}/Claim/$inquire",
                json=inquiry_bundle.dict(),
                headers=headers,
                timeout=60
            )
            response.raise_for_status()
            
            # Parse updated response
            response_bundle = Bundle.parse_obj(response.json())
            claim_response = self._extract_claim_response(response_bundle)
            
            if claim_response:
                bundle_dict = response_bundle.dict()
                pa.fhir_response_bundle = json.loads(json.dumps(bundle_dict, cls=DateTimeEncoder))
                
                if claim_response.outcome == 'complete':
                    pa.status = 'approved'
                    pa.authorization_number = claim_response.preAuthRef
                elif claim_response.outcome == 'error':
                    pa.status = 'denied'
                    pa.denial_reason = self._extract_errors(claim_response)
                
                self.db.commit()
            
            return pa, None
            
        except Exception as e:
            return pa, f"Error checking status: {str(e)}"
    
    def _extract_claim_response(self, bundle: Bundle) -> Optional[ClaimResponse]:
        """Extract ClaimResponse resource from Bundle"""
        for entry in bundle.entry or []:
            if entry.resource and entry.resource.resource_type == 'ClaimResponse':
                return ClaimResponse.parse_obj(entry.resource.dict())
        return None
    
    def _extract_errors(self, claim_response: ClaimResponse) -> str:
        """Extract error messages from ClaimResponse"""
        errors = []
        if claim_response.error:
            for error in claim_response.error:
                if error.code and error.code.text:
                    errors.append(error.code.text)
        return "; ".join(errors) if errors else "PA denied - no reason provided"
    
    def _parse_operation_outcome(self, outcome: OperationOutcome) -> str:
        """Parse OperationOutcome into human-readable error"""
        messages = []
        for issue in outcome.issue or []:
            if issue.diagnostics:
                messages.append(issue.diagnostics)
        return "; ".join(messages) if messages else "Technical error occurred"
    
    def _build_inquiry_bundle(self, pa: PriorAuthorization) -> Bundle:
        """Build inquiry bundle for $inquire operation"""
        # Simplified - would include patient + claim reference
        # Real implementation in PASBundleBuilder
        raise NotImplementedError("Inquiry bundle builder not yet implemented")

