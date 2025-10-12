"""
Canonical Claim Model - Central data structure for health insurance claims
"""
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from pydantic import BaseModel, Field
from app.core.data_core.data_schema import InsuranceType


class PayerInfo(BaseModel):
    """Payer/Insurance information"""
    payer_id: Optional[str] = None
    name: str
    address: str
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    type: Optional[InsuranceType] = None  # Medicare, Medicaid, Commercial, etc.
    

class InsuredInfo(BaseModel):
    """Insured person information"""
    name: str
    member_id: str
    group_number: Optional[str] = None
    date_of_birth: Optional[str] = None
    sex: Optional[str] = None
    address: Optional[str] = None
    relationship_to_patient: str = "self"  # self, spouse, child, other


class ProviderInfo(BaseModel):
    """Provider information"""
    full_name: str
    npi: str
    taxonomy_code: Optional[str] = None
    credentials: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None


class ServiceFacilityInfo(BaseModel):
    """Service facility information"""
    name: str
    npi: str
    address: str
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None


class DiagnosisInfo(BaseModel):
    """Diagnosis information"""
    pointer: str  # A-L
    code: str  # ICD-10-CM code without decimal
    description: Optional[str] = None


class ServiceLine(BaseModel):
    """Individual service line item"""
    date_of_service: str  # YYYY-MM-DD
    date_of_service_end: Optional[str] = None  # For multi-day services
    place_of_service: str  # 2-digit POS code
    cpt_code: str  # 5-character CPT/HCPCS code
    modifiers: List[str] = Field(default_factory=list)  # Up to 4 modifiers
    diagnosis_pointers: List[str] = Field(default_factory=list)  # Up to 4 pointers (A-L)
    charges: float  # Service charges
    units: int = 1  # Number of units
    rendering_provider_npi: str
    is_emergency: bool = False
    is_outside_lab: bool = False
    outside_lab_charges: Optional[float] = None


class ClaimDetails(BaseModel):
    """Additional claim details"""
    patient_condition_related_to: Dict[str, bool] = Field(
        default_factory=lambda: {
            "employment": False,
            "auto_accident": False,
            "other_accident": False
        }
    )
    auto_accident_state: Optional[str] = None
    prior_authorization_number: Optional[str] = None
    hospitalization_dates: Optional[Dict[str, str]] = None  # from/to
    illness_date: Optional[str] = None
    other_date: Optional[str] = None
    unable_to_work_dates: Optional[Dict[str, str]] = None  # from/to
    referring_provider: Optional[ProviderInfo] = None
    additional_info: Optional[str] = None  # Box 19
    accept_assignment: bool = True
    patient_signature_on_file: bool = True
    insured_signature_on_file: bool = True


class ClaimTotals(BaseModel):
    """Claim financial totals"""
    total_charges: float
    amount_paid: float = 0.0


class CanonicalClaimModel(BaseModel):
    """
    Canonical Claim Model - Format-agnostic internal representation of a claim
    
    This model represents a complete professional health claim and can be
    transformed into CMS-1500 PDF, EDI 837P, or payer-specific API formats.
    """
    claim_id: str
    clinic_id: str
    patient_id: str
    encounter_id: Optional[str] = None  # Link to session/appointment
    
    # Payer information
    payer: PayerInfo
    secondary_payer: Optional[PayerInfo] = None
    
    # Patient information
    patient: Dict[str, Any]  # From Demographics model
    
    # Insured information
    insured: InsuredInfo
    secondary_insured: Optional[InsuredInfo] = None
    
    # Provider information
    billing_provider: ProviderInfo
    rendering_provider: ProviderInfo
    referring_provider: Optional[ProviderInfo] = None
    
    # Service facility (if different from billing provider)
    service_facility: Optional[ServiceFacilityInfo] = None
    
    # Claim details
    claim_details: ClaimDetails
    
    # Diagnoses (up to 12 for CMS-1500)
    diagnoses: List[DiagnosisInfo] = Field(default_factory=list, max_length=12)
    
    # Service lines (up to 6 per page for CMS-1500)
    service_lines: List[ServiceLine] = Field(default_factory=list)
    
    # Financial totals
    claim_totals: ClaimTotals
    
    # Metadata
    generated_date: datetime = Field(default_factory=datetime.utcnow)
    status: str = "generated"  # generated, submitted, accepted, rejected, paid, denied
    validation_errors: List[str] = Field(default_factory=list)
    validation_warnings: List[str] = Field(default_factory=list)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            date: lambda v: v.isoformat()
        }


class ServiceContextObject(BaseModel):
    """
    Input DTO for Medical Code Orchestrator
    
    Aggregates uncoded information from upstream modules to be processed
    into a fully coded CanonicalClaimModel.
    """
    patient_id: str
    clinic_id: str
    encounter_id: str  # Session/Appointment ID
    
    # Patient demographics
    patient_demographics: Dict[str, Any]
    
    # Insurance information
    insurance_info: Dict[str, Any]
    secondary_insurance_info: Optional[Dict[str, Any]] = None
    
    # Appointment/Session details
    appointment_details: Dict[str, Any]  # date, duration, location, modality
    additional_sessions: Optional[List[Dict[str, Any]]] = None  # For multi-session claims
    
    # Clinical information
    clinical_diagnoses: List[str]  # Raw diagnosis text (e.g., DSM-5 descriptions)
    service_type: str  # Individual therapy, family therapy, diagnostic eval, etc.
    
    # Provider information
    rendering_provider_id: str
    billing_provider_id: str
    referring_provider_id: Optional[str] = None
    
    # Additional context
    prior_authorization_number: Optional[str] = None
    is_emergency: bool = False
    notes: Optional[str] = None

