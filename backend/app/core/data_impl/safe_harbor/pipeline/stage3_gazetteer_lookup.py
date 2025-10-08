"""
Stage 3: Dictionary-Based Entity Recognition
Detects PHI from known finite sets (names, places)
"""
import os
import re
from typing import List, Set, Optional
from ..models import PHIDetection


class GazetteerLookup:
    """Dictionary-based PHI detection"""
    
    def __init__(self, gazetteer_path: Optional[str] = None, tenant_id: Optional[str] = None):
        self.gazetteer_path = gazetteer_path
        self.tenant_id = tenant_id
        
        # In-memory hash sets for fast lookup
        self.first_names: Set[str] = set()
        self.last_names: Set[str] = set()
        self.cities: Set[str] = set()
        self.states: Set[str] = set()
        self.provider_whitelist: Set[str] = set()
        self.medical_eponyms: Set[str] = set()  # Exclusion list
        
        # Load dictionaries
        if gazetteer_path and os.path.exists(gazetteer_path):
            self._load_gazetteers()
    
    def _load_gazetteers(self):
        """Load dictionary files into memory"""
        # For now, create minimal sets
        # In production, these would load from files
        
        # Common first names (sample)
        self.first_names = {
            "john", "jane", "michael", "mary", "james", "jennifer", "robert",
            "linda", "david", "patricia", "william", "elizabeth", "richard"
        }
        
        # Common last names (sample)
        self.last_names = {
            "smith", "johnson", "williams", "brown", "jones", "garcia", "miller",
            "davis", "rodriguez", "martinez", "wilson", "anderson", "taylor"
        }
        
        # US cities (sample)
        self.cities = {
            "boston", "new york", "los angeles", "chicago", "houston", "phoenix",
            "philadelphia", "san antonio", "san diego", "dallas", "san jose"
        }
        
        # US states
        self.states = {
            "alabama", "alaska", "arizona", "arkansas", "california", "colorado",
            "connecticut", "delaware", "florida", "georgia", "hawaii", "idaho",
            "illinois", "indiana", "iowa", "kansas", "kentucky", "louisiana",
            "maine", "maryland", "massachusetts", "michigan", "minnesota", 
            "mississippi", "missouri", "montana", "nebraska", "nevada",
            "new hampshire", "new jersey", "new mexico", "new york",
            "north carolina", "north dakota", "ohio", "oklahoma", "oregon",
            "pennsylvania", "rhode island", "south carolina", "south dakota",
            "tennessee", "texas", "utah", "vermont", "virginia", "washington",
            "west virginia", "wisconsin", "wyoming"
        }
        
        # Medical eponyms - NOT PHI (exclusion list)
        self.medical_eponyms = {
            "parkinson", "alzheimer", "huntington", "crohn", "addison",
            "cushing", "graves", "hashimoto", "hodgkin", "marfan"
        }
    
    def detect(self, text: str, redact_provider_names: bool = True) -> List[PHIDetection]:
        """
        Detect PHI using dictionary lookups
        Returns list of PHI detections
        """
        detections = []
        
        # Tokenize text into words
        words = re.findall(r'\b[A-Za-z]+\b', text)
        
        # Track positions
        current_pos = 0
        
        for word in words:
            word_lower = word.lower()
            
            # Find word position in text
            word_pos = text.find(word, current_pos)
            if word_pos == -1:
                continue
            current_pos = word_pos + len(word)
            
            # Check if it's an exclusion (medical eponym)
            if word_lower in self.medical_eponyms:
                continue
            
            # Check first names
            if word_lower in self.first_names:
                phi_type = "PATIENT_NAME" if redact_provider_names else "PATIENT_NAME"
                detection = PHIDetection(
                    text=word,
                    start_index=word_pos,
                    end_index=word_pos + len(word),
                    phi_type=phi_type,
                    detection_rule_id="gazetteer_first_name",
                    context={"name_part": "first"}
                )
                detections.append(detection)
            
            # Check last names
            elif word_lower in self.last_names:
                phi_type = "PATIENT_NAME" if redact_provider_names else "PATIENT_NAME"
                detection = PHIDetection(
                    text=word,
                    start_index=word_pos,
                    end_index=word_pos + len(word),
                    phi_type=phi_type,
                    detection_rule_id="gazetteer_last_name",
                    context={"name_part": "last"}
                )
                detections.append(detection)
            
            # Check cities
            elif word_lower in self.cities:
                detection = PHIDetection(
                    text=word,
                    start_index=word_pos,
                    end_index=word_pos + len(word),
                    phi_type="CITY",
                    detection_rule_id="gazetteer_city",
                    context={}
                )
                detections.append(detection)
        
        return detections
