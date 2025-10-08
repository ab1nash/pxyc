"""
Transformation Strategies - Core logical units for PHI obfuscation
"""
from abc import ABC, abstractmethod
from typing import Dict, Any


class TransformationStrategy(ABC):
    """Abstract base for PHI transformation strategies"""
    
    @abstractmethod
    def transform(self, phi_text: str, phi_type: str, context: Dict[str, Any]) -> str:
        """Transform PHI text according to strategy"""
        pass


class RedactionStrategy(TransformationStrategy):
    """Simple suppression with generic placeholder"""
    
    def transform(self, phi_text: str, phi_type: str, context: Dict[str, Any]) -> str:
        return f"[{phi_type}_REDACTED]"


class GeneralizationStrategy(TransformationStrategy):
    """Reduce precision while preserving analytical value"""
    
    def transform(self, phi_text: str, phi_type: str, context: Dict[str, Any]) -> str:
        if phi_type == "DATE":
            # Extract year if available in context
            year = context.get("year")
            if year:
                return f"[{year}]"
            return "[DATE_YEAR_UNKNOWN]"
        
        elif phi_type == "AGE":
            age = context.get("age_value")
            if age and age > 89:
                return "[AGE_90+]"
            elif age:
                # Generalize to decade for other ages if needed
                decade = (age // 10) * 10
                return f"[AGE_{decade}S]"
            return "[AGE_REDACTED]"
        
        # Default to redaction for unknown types
        return f"[{phi_type}_GENERALIZED]"


class PseudonymizationStrategy(TransformationStrategy):
    """Consistent tokenization with referential integrity"""
    
    def transform(self, phi_text: str, phi_type: str, context: Dict[str, Any]) -> str:
        # Get pseudonym from context (provided by pseudonymization engine)
        pseudonym = context.get("pseudonym")
        if pseudonym:
            return pseudonym
        
        # Fallback if no pseudonym provided
        return f"[{phi_type}_UNKNOWN]"


class PassThroughStrategy(TransformationStrategy):
    """No transformation - for whitelisted entities"""
    
    def transform(self, phi_text: str, phi_type: str, context: Dict[str, Any]) -> str:
        return phi_text


class TransformationFactory:
    """Factory for creating transformation strategies"""
    
    _strategies = {
        "REDACT": RedactionStrategy(),
        "GENERALIZE": GeneralizationStrategy(),
        "PSEUDONYMIZE": PseudonymizationStrategy(),
        "PASS_THROUGH": PassThroughStrategy()
    }
    
    @classmethod
    def get_strategy(cls, strategy_type: str) -> TransformationStrategy:
        """Get strategy instance by type"""
        strategy = cls._strategies.get(strategy_type)
        if not strategy:
            # Default to redaction for safety
            return cls._strategies["REDACT"]
        return strategy
