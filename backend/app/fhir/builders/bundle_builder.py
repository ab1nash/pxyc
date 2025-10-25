"""
FHIR Bundle Builders

Assembles complete FHIR Bundles for Da Vinci workflows (PAS, CRD, DTR)
"""
from typing import List
from datetime import datetime
from fhir.resources.bundle import Bundle, BundleEntry
from fhir.resources.claim import Claim
from fhir.resources.codeableconcept import CodeableConcept
from fhir.resources.coding import Coding
from fhir.resources.money import Money
from fhir.resources.reference import Reference

from .patient_builder import PatientBuilder
from .practitioner_builder import PractitionerBuilder
from .organization_builder import OrganizationBuilder
from .coverage_builder import CoverageBuilder
from .condition_builder import ConditionBuilder
from .service_request_builder import ServiceRequestBuilder


class BundleBuilder:
    """Base class for building FHIR Bundles"""
    
    def __init__(self):
        self.entries = []
    
    def add_entry(self, resource, full_url: str = None):
        """Add a resource to the bundle"""
        if not full_url:
            full_url = f"urn:uuid:{resource.id}"
        
        entry = BundleEntry(
            fullUrl=full_url,
            resource=resource
        )
        self.entries.append(entry)
    
    def build(self, bundle_type: str = "collection") -> Bundle:
        """Build the final bundle"""
        return Bundle(
            type=bundle_type,
            timestamp=datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            entry=self.entries if self.entries else None
        )


class PASBundleBuilder(BundleBuilder):
    """
    Build Prior Authorization Support (PAS) Request Bundle
    
    Required resources per Da Vinci PAS IG:
    - Claim (with extension for PAS)
    - Patient
    - Practitioner (rendering provider)
    - Organization (requesting facility)
    - Organization (payer/insurer)
    - Coverage
    - ServiceRequest
    - Condition (diagnosis)
    - DocumentReference (optional - supporting docs)
    - QuestionnaireResponse (optional - from DTR)
    """
    
    def __init__(self, db=None):
        super().__init__()
        self.db = db
        self.patient_builder = PatientBuilder()
        self.practitioner_builder = PractitionerBuilder()
        self.organization_builder = OrganizationBuilder()
        self.coverage_builder = CoverageBuilder()
        self.condition_builder = ConditionBuilder()
        self.service_request_builder = ServiceRequestBuilder()
    
    def build_pa_request(
        self,
        patient_id: str = None,
        appointment_id: str = None,
        payer_id: str = None,
        service_codes: list = None,
        diagnosis_codes: list = None,
        questionnaire_response: dict = None,
        # Legacy parameters for backward compatibility
        pxyc_patient: dict = None,
        pxyc_session: dict = None,
        pxyc_provider: dict = None,
        pxyc_organization: dict = None,
        pxyc_payer: dict = None
    ) -> Bundle:
        """
        Build complete PAS Request Bundle from IDs or objects
        
        Args:
            patient_id: Patient database ID
            appointment_id: Appointment/Session ID
            payer_id: Payer ID
            service_codes: List of CPT codes
            diagnosis_codes: List of ICD-10 codes
            questionnaire_response: Optional DTR response
            pxyc_patient: (Legacy) Patient object dict
            pxyc_session: (Legacy) Session object dict
            pxyc_provider: (Legacy) Provider object dict
            pxyc_organization: (Legacy) Organization object dict
            pxyc_payer: (Legacy) Payer object dict
            
        Returns:
            FHIR Bundle ready for $submit operation
        """
        # Handle legacy parameters
        if pxyc_patient:
            patient_id = pxyc_patient.get('id', 'patient-1')
        if pxyc_session:
            appointment_id = pxyc_session.get('id', 'session-1')
            service_codes = service_codes or [pxyc_session.get('cpt_code', '90834')]
            diagnosis_codes = diagnosis_codes or pxyc_session.get('diagnosis_codes', ['F41.1'])
        if pxyc_payer:
            payer_id = pxyc_payer.get('id', 'payer-1')
        
        # Set defaults for required parameters
        patient_id = patient_id or 'patient-1'
        appointment_id = appointment_id or 'session-1'
        payer_id = payer_id or 'payer-1'
        service_codes = service_codes or ['90834']
        diagnosis_codes = diagnosis_codes or ['F41.1']
        
        from fhir.resources.patient import Patient
        from fhir.resources.practitioner import Practitioner
        from fhir.resources.coverage import Coverage
        from fhir.resources.humanname import HumanName
        from fhir.resources.claim import ClaimInsurance, ClaimItem
        
        # Build Claim resource FIRST (required by PAS server)
        claim = Claim(
            id=f"claim-{appointment_id}",
            status="active",
            type=self._build_claim_type("professional"),
            use="preauthorization",
            patient=Reference(reference=f"Patient/{patient_id}"),
            created=datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            provider=Reference(reference=f"Practitioner/provider-1"),
            priority=self._build_priority("normal"),
            insurance=[ClaimInsurance(
                sequence=1,
                focal=True,
                coverage=Reference(reference=f"Coverage/coverage-{patient_id}")
            )],
            item=[ClaimItem(
                sequence=1,
                productOrService=CodeableConcept(
                    coding=[Coding(
                        system="http://www.ama-assn.org/go/cpt",
                        code=service_codes[0] if service_codes else "90834"
                    )]
                )
            )]
        )
        self.add_entry(claim, f"Claim/{claim.id}")
        
        # Build supporting resources AFTER the Claim
        # Build Patient resource
        patient = Patient(
            id=patient_id,
            name=[HumanName(family="TestPatient", given=["Test"])],
            gender="unknown"
        )
        self.add_entry(patient, f"Patient/{patient_id}")
        
        # Build Practitioner resource
        practitioner = Practitioner(
            id="provider-1",
            name=[HumanName(family="TestProvider", given=["Doctor"])]
        )
        self.add_entry(practitioner, f"Practitioner/provider-1")
        
        # Build Coverage resource
        coverage = Coverage(
            id=f"coverage-{patient_id}",
            status="active",
            kind="insurance",
            beneficiary=Reference(reference=f"Patient/{patient_id}"),
            insurer=Reference(reference="Organization/payer-1")
        )
        self.add_entry(coverage, f"Coverage/coverage-{patient_id}")
        
        # Build Organization (payer)
        from fhir.resources.organization import Organization
        organization = Organization(
            id="payer-1",
            name="Test Payer Organization",
            active=True
        )
        self.add_entry(organization, f"Organization/{organization.id}")
        
        # Build Condition resources for diagnosis codes
        if diagnosis_codes:
            from fhir.resources.condition import Condition
            for code in diagnosis_codes:
                condition = Condition(
                    id=f"condition-{code}",
                    clinicalStatus=CodeableConcept(
                        coding=[Coding(
                            system="http://terminology.hl7.org/CodeSystem/condition-clinical",
                            code="active"
                        )]
                    ),
                    code=CodeableConcept(
                        coding=[Coding(
                            system="http://hl7.org/fhir/sid/icd-10-cm",
                            code=code
                        )]
                    ),
                    subject=Reference(reference=f"Patient/{patient_id}")
                )
                self.add_entry(condition, f"Condition/{condition.id}")
        
        # Build ServiceRequest for the service codes
        if service_codes:
            from fhir.resources.servicerequest import ServiceRequest
            from fhir.resources.codeablereference import CodeableReference
            service_request = ServiceRequest(
                id=f"servicerequest-{appointment_id}",
                status="active",
                intent="order",
                code=CodeableReference(
                    concept=CodeableConcept(
                        coding=[Coding(
                            system="http://www.ama-assn.org/go/cpt",
                            code=service_codes[0]
                        )]
                    )
                ),
                subject=Reference(reference=f"Patient/{patient_id}"),
                requester=Reference(reference=f"Practitioner/provider-1")
            )
            self.add_entry(service_request, f"ServiceRequest/{service_request.id}")
        
        return self.build(bundle_type="collection")
    
    def _build_pas_claim(
        self,
        pxyc_session,
        patient_id: str,
        provider_id: str,
        org_id: str,
        payer_id: str
    ) -> Claim:
        """Build PAS-specific Claim resource"""
        # Extract session info
        if hasattr(pxyc_session, 'id'):
            session_id = pxyc_session.id
            cpt_code = getattr(pxyc_session, 'cpt_code', '90834')
            diagnosis = getattr(pxyc_session, 'diagnosis', None)
        else:
            session_id = pxyc_session.get('id')
            cpt_code = pxyc_session.get('cpt_code', '90834')
            diagnosis = pxyc_session.get('diagnosis')
        
        # Build claim
        claim = Claim(
            id=f"claim-{session_id}",
            status="active",
            type=self._build_claim_type("professional"),
            use="preauthorization",  # Critical: indicates this is a PA request
            patient=Reference(reference=f"Patient/{patient_id}"),
            created=datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            provider=Reference(reference=f"Practitioner/{provider_id}"),
            priority=self._build_priority("normal"),
            diagnosis=self._build_diagnosis_list(diagnosis, patient_id) if diagnosis else None,
            insurance=[self._build_insurance(payer_id, patient_id)],
            item=[self._build_claim_item(cpt_code)]
        )
        
        return claim
    
    def _build_claim_type(self, type_code: str) -> CodeableConcept:
        """Build claim type CodeableConcept"""
        return CodeableConcept(
            coding=[Coding(
                system="http://terminology.hl7.org/CodeSystem/claim-type",
                code=type_code
            )]
        )
    
    def _build_priority(self, priority: str) -> CodeableConcept:
        """Build priority CodeableConcept"""
        return CodeableConcept(
            coding=[Coding(
                system="http://terminology.hl7.org/CodeSystem/processpriority",
                code=priority
            )]
        )
    
    def _build_diagnosis_list(self, diagnosis: str, patient_id: str) -> list:
        """Build Claim.diagnosis list"""
        # Parse diagnosis code
        if ' - ' in diagnosis:
            code = diagnosis.split(' - ')[0].strip()
        else:
            code = diagnosis.strip()
        
        return [{
            "sequence": 1,
            "diagnosisCodeableConcept": CodeableConcept(
                coding=[Coding(
                    system="http://hl7.org/fhir/sid/icd-10-cm",
                    code=code
                )]
            ).dict()
        }]
    
    def _build_insurance(self, payer_id: str, patient_id: str):
        """Build Claim.insurance"""
        return {
            "sequence": 1,
            "focal": True,
            "coverage": Reference(reference=f"Coverage/coverage-{patient_id}").dict()
        }
    
    def _build_claim_item(self, cpt_code: str):
        """Build Claim.item for service"""
        return {
            "sequence": 1,
            "productOrService": CodeableConcept(
                coding=[Coding(
                    system="http://www.ama-assn.org/go/cpt",
                    code=cpt_code
                )]
            ).dict(),
            "unitPrice": Money(value=150.0, currency="USD").dict(),
            "net": Money(value=150.0, currency="USD").dict()
        }

