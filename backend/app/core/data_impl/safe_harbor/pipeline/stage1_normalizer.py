"""
Stage 1: Text Normalization
Prepares text for reliable PHI detection
"""
import unicodedata
from typing import Tuple


class TextNormalizer:
    """Normalizes text while preserving original for context"""
    
    def normalize(self, text: str) -> Tuple[str, str]:
        """
        Normalize text for detection
        Returns: (normalized_text, original_text)
        """
        if not text:
            return "", text
        
        # Unicode normalization
        normalized = unicodedata.normalize('NFC', text)
        
        # Standardize whitespace
        normalized = ' '.join(normalized.split())
        
        # Normalize dashes
        normalized = normalized.replace('–', '-').replace('—', '-')
        
        # Keep original for context-aware rules
        return normalized, text
