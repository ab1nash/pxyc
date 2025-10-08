"""
Safe Harbor Models
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class DeidentificationRequest:
    """Request for de-identification"""
    document_id: str
    tenant_id: str
    text_fields: Dict[str, str]  # e.g., {"assessment": "...", "diagnosis": "..."}
    options: Optional[Dict] = None


@dataclass
class PHITransformation:
    """Details of a single PHI transformation"""
    field_name: str
    original_start_index: int
    original_end_index: int
    phi_type: str
    pseudonym: str
    detection_rule_id: str


@dataclass
class DeidentificationResponse:
    """Response from de-identification"""
    document_id: str
    sanitized_text_fields: Dict[str, str]
    transformations: List[PHITransformation] = field(default_factory=list)
    status: str = "SUCCESS"  # SUCCESS or FAILURE
    error_message: Optional[str] = None
    metadata: Dict = field(default_factory=dict)


@dataclass
class PHIDetection:
    """Internal model for detected PHI"""
    text: str
    start_index: int
    end_index: int
    phi_type: str
    detection_rule_id: str
    confidence: float = 1.0  # For future use
    context: Dict = field(default_factory=dict)  # Extra info for transformation
