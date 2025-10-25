"""
Payer Model - For insurance payers with FHIR endpoints
"""
from sqlalchemy import Column, String, Boolean, JSON
from app.database import Base


class Payer(Base):
    """Insurance payer with Da Vinci FHIR endpoints"""
    __tablename__ = "payers"
    
    id = Column(String, primary_key=True)
    name = Column(String(200), nullable=False)
    payer_identifier = Column(String(50), nullable=True, index=True)  # Official payer ID
    
    # Da Vinci FHIR endpoints
    payer_fhir_endpoint_crd = Column(String(500), nullable=True)  # Coverage Requirements Discovery
    payer_fhir_endpoint_dtr = Column(String(500), nullable=True)  # Documentation Templates & Rules
    payer_fhir_endpoint_pas = Column(String(500), nullable=True)  # Prior Authorization Support
    payer_auth_server_endpoint = Column(String(500), nullable=True)  # OAuth token endpoint
    
    # Supported workflows
    supported_workflows = Column(JSON, nullable=True)  # ["CRD", "DTR", "PAS"]
    
    # Configuration
    requires_pre_auth_codes = Column(JSON, nullable=True)  # List of CPT codes requiring PA
    
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<Payer {self.name}>"
    
    def supports_workflow(self, workflow: str) -> bool:
        """Check if payer supports a specific workflow"""
        if not self.supported_workflows:
            return False
        return workflow.upper() in [w.upper() for w in self.supported_workflows]
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "payer_identifier": self.payer_identifier,
            "payer_fhir_endpoint_crd": self.payer_fhir_endpoint_crd,
            "payer_fhir_endpoint_dtr": self.payer_fhir_endpoint_dtr,
            "payer_fhir_endpoint_pas": self.payer_fhir_endpoint_pas,
            "payer_auth_server_endpoint": self.payer_auth_server_endpoint,
            "supported_workflows": self.supported_workflows,
            "requires_pre_auth_codes": self.requires_pre_auth_codes,
            "is_active": self.is_active,
        }

