"""
Pipeline Orchestrator - Coordinates all detection and transformation stages
"""
from typing import List, Dict, Tuple
from ..models import PHIDetection, PHITransformation
from ..engines.transformation_strategy import TransformationFactory
from ..engines.pseudonymization_engine import PseudonymizationEngine
from .stage1_normalizer import TextNormalizer
from .stage2_regex_matcher import RegexMatcher
from .stage3_gazetteer_lookup import GazetteerLookup
from .stage4_heuristic_engine import HeuristicEngine


class PipelineOrchestrator:
    """Orchestrates multi-stage PHI detection and transformation"""
    
    def __init__(self, config, tenant_id: str):
        self.config = config
        self.tenant_id = tenant_id
        
        # Initialize stages
        self.normalizer = TextNormalizer()
        self.regex_matcher = RegexMatcher()
        self.gazetteer = GazetteerLookup(
            gazetteer_path=config.gazetteer_path,
            tenant_id=tenant_id
        )
        self.heuristic_engine = HeuristicEngine(
            enable_heuristics=config.enable_heuristics
        )
    
    def process_text(
        self, 
        text: str, 
        field_name: str,
        pseudo_engine: PseudonymizationEngine
    ) -> Tuple[str, List[PHITransformation]]:
        """
        Process text through full pipeline
        Returns: (sanitized_text, transformations)
        """
        if not text:
            return text, []
        
        # Stage 1: Normalize
        normalized_text, original_text = self.normalizer.normalize(text)
        
        # Stage 2: Regex matching
        detections = self.regex_matcher.detect(normalized_text)
        
        # Stage 3: Gazetteer lookup
        gazetteer_detections = self.gazetteer.detect(
            normalized_text,
            redact_provider_names=self.config.redact_provider_names
        )
        detections.extend(gazetteer_detections)
        
        # Stage 4: Heuristic rules
        heuristic_detections = self.heuristic_engine.detect(normalized_text)
        detections.extend(heuristic_detections)
        
        # Remove overlapping detections (keep first/highest confidence)
        detections = self._remove_overlaps(detections)
        
        # Sort by position for proper replacement
        detections.sort(key=lambda d: d.start_index)
        
        # Stage 5: Apply transformations
        sanitized_text, transformations = self._apply_transformations(
            original_text,
            detections,
            field_name,
            pseudo_engine
        )
        
        return sanitized_text, transformations
    
    def _remove_overlaps(self, detections: List[PHIDetection]) -> List[PHIDetection]:
        """Remove overlapping detections, keeping first one"""
        if not detections:
            return []
        
        # Sort by start position
        sorted_detections = sorted(detections, key=lambda d: d.start_index)
        
        non_overlapping = [sorted_detections[0]]
        
        for detection in sorted_detections[1:]:
            last = non_overlapping[-1]
            # Check if current detection overlaps with last kept one
            if detection.start_index >= last.end_index:
                non_overlapping.append(detection)
        
        return non_overlapping
    
    def _apply_transformations(
        self,
        text: str,
        detections: List[PHIDetection],
        field_name: str,
        pseudo_engine: PseudonymizationEngine
    ) -> Tuple[str, List[PHITransformation]]:
        """Apply transformations to detected PHI"""
        if not detections:
            return text, []
        
        transformations = []
        result_parts = []
        last_end = 0
        
        for detection in detections:
            # Add text before this PHI
            result_parts.append(text[last_end:detection.start_index])
            
            # Get transformation strategy for this PHI type
            strategy_type = self.config.get_transformation_strategy(detection.phi_type)
            strategy = TransformationFactory.get_strategy(strategy_type)
            
            # Prepare context for transformation
            context = detection.context.copy()
            
            # For pseudonymization, get consistent pseudonym
            if strategy_type == "PSEUDONYMIZE":
                pseudonym = pseudo_engine.get_pseudonym(detection.text, detection.phi_type)
                context["pseudonym"] = pseudonym
            
            # Apply transformation
            transformed_text = strategy.transform(
                detection.text,
                detection.phi_type,
                context
            )
            
            result_parts.append(transformed_text)
            
            # Record transformation
            transformation = PHITransformation(
                field_name=field_name,
                original_start_index=detection.start_index,
                original_end_index=detection.end_index,
                phi_type=detection.phi_type,
                pseudonym=transformed_text,
                detection_rule_id=detection.detection_rule_id
            )
            transformations.append(transformation)
            
            last_end = detection.end_index
        
        # Add remaining text
        result_parts.append(text[last_end:])
        
        sanitized_text = ''.join(result_parts)
        return sanitized_text, transformations
