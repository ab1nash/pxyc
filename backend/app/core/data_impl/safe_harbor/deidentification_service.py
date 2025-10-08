"""
De-identification Service - Main service for HIPAA Safe Harbor compliance
"""
from typing import Dict, Optional
from app.core.logging_core import Logger, LogAction
from .models import DeidentificationRequest, DeidentificationResponse, PHITransformation
from .config.safe_harbor_config import SafeHarborConfig
from .engines.pseudonymization_engine import PseudonymizationEngine
from .pipeline.pipeline_orchestrator import PipelineOrchestrator


class DeidentificationService:
    """
    Main service for de-identifying PHI in clinical text
    Implements HIPAA Safe Harbor method
    """
    
    def __init__(self, config: Optional[SafeHarborConfig] = None):
        self.config = config or SafeHarborConfig()
    
    def deidentify(self, request: DeidentificationRequest) -> DeidentificationResponse:
        """
        De-identify text fields according to HIPAA Safe Harbor
        
        This is the main entry point for the safe harbor module
        """
        try:
            # Create pseudonymization engine for this document
            pseudo_engine = PseudonymizationEngine(
                document_id=request.document_id,
                tenant_id=request.tenant_id,
                cross_doc_consistency=self.config.enable_cross_document_consistency,
                tenant_salt=None  # TODO: Load from secrets manager if cross-doc enabled
            )
            
            # Create pipeline orchestrator
            pipeline = PipelineOrchestrator(self.config, request.tenant_id)
            
            # Process each text field
            sanitized_fields = {}
            all_transformations = []
            
            for field_name, field_text in request.text_fields.items():
                sanitized_text, transformations = pipeline.process_text(
                    field_text,
                    field_name,
                    pseudo_engine
                )
                
                sanitized_fields[field_name] = sanitized_text
                all_transformations.extend(transformations)
            
            # Get statistics
            stats = pseudo_engine.get_stats()
            phi_counts = self._count_phi_by_type(all_transformations)
            
            # Log to GCP (without PHI)
            Logger.log(
                action=LogAction.SDH_DATA_ANONYMIZED,
                user_id="system",  # System action, no specific user
                clinic_id=request.tenant_id,
                details={
                    "document_id": request.document_id,
                    "fields_processed": list(request.text_fields.keys()),
                    "phi_types_found": list(phi_counts.keys()),
                    "total_phi_count": len(all_transformations)
                }
            )
            
            # Build response
            response = DeidentificationResponse(
                document_id=request.document_id,
                sanitized_text_fields=sanitized_fields,
                transformations=all_transformations,
                status="SUCCESS",
                metadata={
                    "total_phi_found": len(all_transformations),
                    "phi_counts_by_type": phi_counts,
                    "pseudonym_stats": stats
                }
            )
            
            return response
            
        except Exception as e:
            # Fail closed - never return raw or partial data
            error_msg = f"De-identification failed: {str(e)}"
            
            # Log error (without PHI)
            Logger.log(
                action=LogAction.SDH_DATA_ACCESSED,
                user_id="system",
                clinic_id=request.tenant_id,
                details={
                    "document_id": request.document_id,
                    "error": "deidentification_failed",
                    "status": "FAILURE"
                }
            )
            
            return DeidentificationResponse(
                document_id=request.document_id,
                sanitized_text_fields={},
                transformations=[],
                status="FAILURE",
                error_message=error_msg
            )
    
    def _count_phi_by_type(self, transformations: list) -> Dict[str, int]:
        """Count PHI instances by type"""
        counts = {}
        for transformation in transformations:
            phi_type = transformation.phi_type
            counts[phi_type] = counts.get(phi_type, 0) + 1
        return counts
