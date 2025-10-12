"""
Medical Code Orchestrator - Main orchestration engine for claim coding

Coordinates the execution of all coding engines in the correct sequence
to transform a ServiceContextObject into a CanonicalClaimModel.
"""
from typing import List, Optional
from datetime import datetime

from app.models.canonical_claim import ServiceContextObject, CanonicalClaimModel
from .diagnosis_engine import DiagnosisCodingEngine
from .procedure_engine import ProcedureCodingEngine
from .provider_engine import ProviderFacilityEngine


class MedicalCodeOrchestrator:
    """
    Medical Code Orchestrator
    
    Processes a ServiceContextObject through a pipeline of engines to produce
    a fully coded CanonicalClaimModel ready for claim generation.
    
    Processing Order:
        1. Diagnosis Coding Engine
        2. Procedure & Service Coding Engine (CPT, POS, Modifiers)
        3. Provider and Facility Information Engine
    """
    
    def __init__(self, clinic_id: str):
        """
        Initialize orchestrator with clinic context
        
        Args:
            clinic_id: Clinic identifier
        """
        self.clinic_id = clinic_id
        
        # Initialize engines
        self.diagnosis_engine = DiagnosisCodingEngine(clinic_id)
        self.procedure_engine = ProcedureCodingEngine(clinic_id)
        self.provider_engine = ProviderFacilityEngine(clinic_id)
    
    def process(self, service_context: ServiceContextObject) -> CanonicalClaimModel:
        """
        Process ServiceContextObject through coding pipeline
        
        Args:
            service_context: Uncoded service context with clinical and admin data
            
        Returns:
            Fully coded CanonicalClaimModel
            
        Raises:
            ValueError: If validation fails at any stage
        """
        self.log("Starting claim coding orchestration", "INFO")
        
        # Initialize context dictionary for passing between engines
        context = {
            "service_context": service_context,
            "clinic_id": self.clinic_id,
            "validation_errors": [],
            "validation_warnings": []
        }
        
        # Stage 1: Diagnosis Coding
        self.log("Stage 1: Processing diagnoses", "INFO")
        context = self.diagnosis_engine.process(context)
        
        # Stage 2: Procedure & Service Coding
        self.log("Stage 2: Processing procedures and services", "INFO")
        context = self.procedure_engine.process(context)
        
        # Stage 3: Provider & Facility Information
        self.log("Stage 3: Processing provider and facility info", "INFO")
        context = self.provider_engine.process(context)
        
        # Build CanonicalClaimModel from processed context
        self.log("Building canonical claim model", "INFO")
        canonical_claim = self._build_canonical_claim(context)
        
        # Validate final claim (only fail on errors, not warnings)
        has_critical_errors = not self._validate_claim(canonical_claim)
        
        if canonical_claim.validation_warnings:
            self.log(f"Claim has {len(canonical_claim.validation_warnings)} warning(s)", "WARN")
            for warning in canonical_claim.validation_warnings:
                self.log(f"  - {warning}", "WARN")
        
        if has_critical_errors:
            self.log("Claim validation failed with critical errors", "ERROR")
            raise ValueError(f"Claim validation failed: {canonical_claim.validation_errors}")
        
        self.log("Claim coding completed successfully", "INFO")
        return canonical_claim
    
    def _build_canonical_claim(self, context: dict) -> CanonicalClaimModel:
        """
        Build CanonicalClaimModel from processed context
        
        Args:
            context: Processed context with all coded information
            
        Returns:
            CanonicalClaimModel instance
        """
        from app.models.canonical_claim import (
            PayerInfo, InsuredInfo, ProviderInfo, 
            ClaimDetails, ClaimTotals
        )
        
        service_context = context["service_context"]
        
        # Build payer info
        payer = PayerInfo(**context.get("payer_info", {}))
        
        # Build insured info
        insured = InsuredInfo(**context.get("insured_info", {}))
        
        # Build provider info
        billing_provider = ProviderInfo(**context.get("billing_provider", {}))
        rendering_provider = ProviderInfo(**context.get("rendering_provider", {}))
        
        # Build claim details
        claim_details = ClaimDetails(
            prior_authorization_number=service_context.prior_authorization_number,
            patient_condition_related_to={
                "employment": False,
                "auto_accident": False,
                "other_accident": False
            }
        )
        
        # Calculate totals
        service_lines = context.get("service_lines", [])
        total_charges = sum(line.charges for line in service_lines)
        claim_totals = ClaimTotals(
            total_charges=total_charges,
            amount_paid=0.0
        )
        
        # Build canonical claim
        canonical_claim = CanonicalClaimModel(
            claim_id=f"CLM-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{service_context.encounter_id[:8]}",
            clinic_id=self.clinic_id,
            patient_id=service_context.patient_id,
            encounter_id=service_context.encounter_id,
            payer=payer,
            patient=service_context.patient_demographics,
            insured=insured,
            billing_provider=billing_provider,
            rendering_provider=rendering_provider,
            service_facility=context.get("service_facility"),
            claim_details=claim_details,
            diagnoses=context.get("diagnoses", []),
            service_lines=service_lines,
            claim_totals=claim_totals,
            generated_date=datetime.utcnow(),
            status="generated",
            validation_errors=context.get("validation_errors", []),
            validation_warnings=context.get("validation_warnings", [])
        )
        
        return canonical_claim
    
    def _validate_claim(self, claim: CanonicalClaimModel) -> bool:
        """
        Validate the final canonical claim
        
        Args:
            claim: CanonicalClaimModel to validate
            
        Returns:
            True if valid, False otherwise
        """
        errors = []
        
        # Must have at least one diagnosis
        if not claim.diagnoses:
            errors.append("Claim must have at least one diagnosis")
        
        # Must have at least one service line
        if not claim.service_lines:
            errors.append("Claim must have at least one service line")
        
        # Service lines must reference valid diagnosis pointers
        valid_pointers = set(d.pointer for d in claim.diagnoses)
        for line in claim.service_lines:
            for pointer in line.diagnosis_pointers:
                if pointer not in valid_pointers:
                    errors.append(f"Service line references invalid diagnosis pointer: {pointer}")
        
        # Update validation errors
        claim.validation_errors.extend(errors)
        
        return len(errors) == 0
    
    def log(self, message: str, level: str = "INFO"):
        """Helper method for logging"""
        print(f"[{level}] MedicalCodeOrchestrator: {message}")

