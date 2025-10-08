"""
Stage 4: Heuristic and Contextual Rules
Detects narrative PHI using linguistic context
"""
import re
from typing import List
from ..models import PHIDetection


class HeuristicEngine:
    """Context-aware PHI detection using heuristic rules"""
    
    def __init__(self, enable_heuristics: bool = True):
        self.enabled = enable_heuristics
    
    def detect(self, text: str) -> List[PHIDetection]:
        """
        Detect narrative PHI using contextual rules
        Returns list of PHI detections
        """
        if not self.enabled:
            return []
        
        detections = []
        
        # Age detection with context
        detections.extend(self._detect_ages(text))
        
        # Relative dates
        detections.extend(self._detect_relative_dates(text))
        
        # Address patterns
        detections.extend(self._detect_addresses(text))
        
        return detections
    
    def _detect_ages(self, text: str) -> List[PHIDetection]:
        """Detect age mentions with contextual patterns"""
        detections = []
        
        # Pattern: "XX year old", "XX-year-old", "XX yo", "XX y/o"
        age_patterns = [
            (r'(\d+)\s*(?:year[s]?[\s-]old|yo|y/o)', "age_explicit"),
            (r'age\s+(?:of\s+)?(\d+)', "age_of"),
            (r'(?:in\s+(?:his|her)\s+)(twenties|thirties|forties|fifties|sixties|seventies|eighties|nineties)', "age_decade"),
        ]
        
        for pattern, rule_id in age_patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                # Extract age value
                age_text = match.group(1) if match.lastindex else match.group(0)
                
                # Convert decade words to numbers
                decade_map = {
                    "twenties": 25, "thirties": 35, "forties": 45,
                    "fifties": 55, "sixties": 65, "seventies": 75,
                    "eighties": 85, "nineties": 95
                }
                
                age_value = None
                if age_text.isdigit():
                    age_value = int(age_text)
                elif age_text.lower() in decade_map:
                    age_value = decade_map[age_text.lower()]
                
                detection = PHIDetection(
                    text=match.group(0),
                    start_index=match.start(),
                    end_index=match.end(),
                    phi_type="AGE",
                    detection_rule_id=f"heuristic_{rule_id}",
                    context={"age_value": age_value}
                )
                detections.append(detection)
        
        return detections
    
    def _detect_relative_dates(self, text: str) -> List[PHIDetection]:
        """Detect relative date expressions"""
        detections = []
        
        # Pattern: "X days/weeks/months/years ago/prior"
        relative_patterns = [
            (r'\d+\s+(?:day|week|month|year)s?\s+(?:ago|prior)', "relative_time_ago"),
            (r'last\s+(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)', "last_weekday"),
            (r'(?:on|since)\s+(?:christmas|thanksgiving|new\s+year|easter)', "holiday_reference"),
        ]
        
        for pattern, rule_id in relative_patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                detection = PHIDetection(
                    text=match.group(0),
                    start_index=match.start(),
                    end_index=match.end(),
                    phi_type="DATE",
                    detection_rule_id=f"heuristic_{rule_id}",
                    context={"relative": True}
                )
                detections.append(detection)
        
        return detections
    
    def _detect_addresses(self, text: str) -> List[PHIDetection]:
        """Detect address patterns with context"""
        detections = []
        
        # Pattern: "lives at", "address is" followed by number and street
        address_patterns = [
            (r'(?:lives\s+at|address\s+is|resides\s+at)\s+\d+\s+[A-Za-z\s]+(?:street|st|avenue|ave|road|rd|drive|dr|lane|ln|boulevard|blvd)', "address_explicit"),
        ]
        
        for pattern, rule_id in address_patterns:
            for match in re.finditer(pattern, text, re.IGNORECASE):
                detection = PHIDetection(
                    text=match.group(0),
                    start_index=match.start(),
                    end_index=match.end(),
                    phi_type="ADDRESS",
                    detection_rule_id=f"heuristic_{rule_id}",
                    context={}
                )
                detections.append(detection)
        
        return detections
