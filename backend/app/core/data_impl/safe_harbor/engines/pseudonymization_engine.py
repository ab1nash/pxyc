"""
Pseudonymization Engine - Consistent token generation
"""
import hashlib
from typing import Dict, Optional


class PseudonymizationEngine:
    """
    Manages consistent pseudonym generation for PHI
    Supports both intra-document and cross-document consistency
    """
    
    def __init__(self, document_id: str, tenant_id: str, 
                 cross_doc_consistency: bool = False,
                 tenant_salt: Optional[str] = None):
        self.document_id = document_id
        self.tenant_id = tenant_id
        self.cross_doc_consistency = cross_doc_consistency
        self.tenant_salt = tenant_salt
        
        # Intra-document mapping: {(phi_text, phi_type): pseudonym}
        self._mapping: Dict[tuple, str] = {}
        
        # Counters per PHI type: {phi_type: counter}
        self._counters: Dict[str, int] = {}
    
    def get_pseudonym(self, phi_text: str, phi_type: str) -> str:
        """
        Get consistent pseudonym for PHI
        Returns same pseudonym for same (phi_text, phi_type) within scope
        """
        key = (phi_text, phi_type)
        
        # Check if already mapped
        if key in self._mapping:
            return self._mapping[key]
        
        # Generate new pseudonym
        if self.cross_doc_consistency and self.tenant_salt:
            pseudonym = self._generate_cross_doc_pseudonym(phi_text, phi_type)
        else:
            pseudonym = self._generate_intra_doc_pseudonym(phi_type)
        
        # Store mapping
        self._mapping[key] = pseudonym
        return pseudonym
    
    def _generate_intra_doc_pseudonym(self, phi_type: str) -> str:
        """Generate simple sequential pseudonym for document"""
        # Increment counter for this type
        if phi_type not in self._counters:
            self._counters[phi_type] = 0
        
        self._counters[phi_type] += 1
        return f"[{phi_type}_{self._counters[phi_type]}]"
    
    def _generate_cross_doc_pseudonym(self, phi_text: str, phi_type: str) -> str:
        """
        Generate deterministic pseudonym using HMAC
        Same input always produces same output for given tenant
        """
        # Create deterministic hash
        message = f"{phi_text}|{phi_type}".encode('utf-8')
        salt = self.tenant_salt.encode('utf-8') if self.tenant_salt else b''
        
        hash_obj = hashlib.sha256(salt + message)
        hash_hex = hash_obj.hexdigest()
        
        # Take first 8 chars for readability
        token = hash_hex[:8].upper()
        return f"[{phi_type}_{token}]"
    
    def get_stats(self) -> Dict[str, int]:
        """Get statistics on pseudonymization"""
        return {
            "total_mappings": len(self._mapping),
            "types_processed": len(self._counters),
            "counters": self._counters.copy()
        }
