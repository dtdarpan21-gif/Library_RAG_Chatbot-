"""Hallucination detection and prevention."""

import re
from typing import List, Dict, Any, Optional, Tuple
from ..utils.logger import logger
from ..utils.helpers import count_tokens

class HallucinationGuard:
    """Guard against hallucinations in AI responses."""
    
    def __init__(self):
        """Initialize hallucination guard."""
        self.confidence_threshold = 0.01
        self.uncertainty_phrases = [
            "i'm not sure",
            "i don't know",
            "i'm not certain",
            "it's possible that",
            "it might be",
            "i think",
            "probably",
            "maybe",
            "perhaps",
            "it seems",
            "appears to be"
        ]
        
        self.warning_phrases = [
            "based on my training data",
            "as an ai",
            "i cannot access real-time",
            "i don't have access to",
            "i cannot browse",
            "as of my last update"
        ]
    
    def validate_response(
        self,
        response: str,
        context: str,
        query: str
    ) -> Tuple[bool, float, List[str]]:
        """Validate response against context and detect hallucinations."""
        issues = []
        confidence_score = 1.0
        
        try:
            # Check for uncertainty indicators
            uncertainty_score = self._check_uncertainty(response)
            confidence_score *= (1 - uncertainty_score)
            
            if uncertainty_score > 0.5:
                issues.append(f"High uncertainty detected (score: {uncertainty_score:.2f})")
            
            # Check context grounding
            grounding_score = self._check_context_grounding(response, context)
            confidence_score *= grounding_score
            
            if grounding_score < 0.01:
                issues.append(f"Poor context grounding (score: {grounding_score:.2f})")
            
            # Check for factual consistency
            consistency_score = self._check_factual_consistency(response, context)
            confidence_score *= consistency_score
            
            if consistency_score < 0.01:
                issues.append(f"Potential factual inconsistency (score: {consistency_score:.2f})")
            
            # Check for warning phrases
            warning_count = self._count_warning_phrases(response)
            if warning_count > 0:
                issues.append(f"Contains {warning_count} AI limitation warnings")
                confidence_score *= 0.9
            
            # Check response relevance
            relevance_score = self._check_relevance(response, query)
            confidence_score *= relevance_score
            
            if relevance_score < 0.6:
                issues.append(f"Low query relevance (score: {relevance_score:.2f})")
            
            is_valid = confidence_score >= self.confidence_threshold and len(issues) <= 2
            
            logger.debug(f"Response validation - Valid: {is_valid}, Confidence: {confidence_score:.2f}")
            
            return is_valid, confidence_score, issues
            
        except Exception as e:
            logger.error(f"Error validating response: {e}")
            return False, 0.0, [f"Validation error: {str(e)}"]
    
    def _check_uncertainty(self, response: str) -> float:
        """Check for uncertainty indicators in the response."""
        response_lower = response.lower()
        uncertainty_count = 0
        
        for phrase in self.uncertainty_phrases:
            uncertainty_count += response_lower.count(phrase)
        
        # Normalize by response length
        response_words = len(response.split())
        uncertainty_ratio = uncertainty_count / max(response_words / 10, 1)
        
        return min(uncertainty_ratio, 1.0)
    
    def _check_context_grounding(self, response: str, context: str) -> float:
        """Check how well the response is grounded in the provided context."""
        if not context.strip():
            return 0.3  # Low score if no context provided
        
        try:
            # Simple overlap scoring (can be enhanced with semantic similarity)
            response_words = set(response.lower().split())
            context_words = set(context.lower().split())
            
            # Remove common stop words for better scoring
            stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'must'}
            
            response_words -= stop_words
            context_words -= stop_words
            
            if not response_words:
                return 0.5
            
            # Calculate word overlap
            overlap = len(response_words & context_words)
            overlap_ratio = overlap / len(response_words)
            
            # Bonus for using context-specific terms
            context_specific_words = [word for word in context_words if len(word) > 6]
            specific_overlap = len([word for word in response_words if word in context_specific_words])
            specific_bonus = specific_overlap / max(len(context_specific_words), 1) * 0.3
            
            grounding_score = min(overlap_ratio + specific_bonus, 1.0)
            return max(grounding_score, 0.1)
            
        except Exception as e:
            logger.error(f"Error checking context grounding: {e}")
            return 0.5
    
    def _check_factual_consistency(self, response: str, context: str) -> float:
        """Check for factual consistency between response and context."""
        try:
            # Simple heuristic: look for numbers, dates, names that might be inconsistent
            response_entities = self._extract_entities(response)
            context_entities = self._extract_entities(context)
            
            if not response_entities:
                return 0.8  # No specific claims to verify
            
            consistent_entities = 0
            for entity in response_entities:
                if any(entity.lower() in context_entity.lower() or 
                      context_entity.lower() in entity.lower() 
                      for context_entity in context_entities):
                    consistent_entities += 1
            
            consistency_ratio = consistent_entities / len(response_entities)
            return max(consistency_ratio, 0.3)
            
        except Exception as e:
            logger.error(f"Error checking factual consistency: {e}")
            return 0.7
    
    def _extract_entities(self, text: str) -> List[str]:
        """Extract potential entities (numbers, dates, proper nouns) from text."""
        entities = []
        
        # Extract numbers
        numbers = re.findall(r'\b\d+(?:\.\d+)?\b', text)
        entities.extend(numbers)
        
        # Extract years
        years = re.findall(r'\b(19|20)\d{2}\b', text)
        entities.extend(years)
        
        # Extract capitalized words (potential proper nouns)
        proper_nouns = re.findall(r'\b[A-Z][a-z]+\b', text)
        entities.extend(proper_nouns)
        
        return entities
    
    def _count_warning_phrases(self, response: str) -> int:
        """Count AI limitation warning phrases."""
        response_lower = response.lower()
        count = 0
        
        for phrase in self.warning_phrases:
            count += response_lower.count(phrase)
        
        return count
    
    def _check_relevance(self, response: str, query: str) -> float:
        """Check if response is relevant to the query."""
        try:
            query_words = set(query.lower().split())
            response_words = set(response.lower().split())
            
            # Remove stop words
            stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'must', 'what', 'how', 'why', 'where', 'when', 'who'}
            
            query_words -= stop_words
            response_words -= stop_words
            
            if not query_words:
                return 0.8
            
            overlap = len(query_words & response_words)
            relevance_score = overlap / len(query_words)
            
            return max(relevance_score, 0.2)
            
        except Exception as e:
            logger.error(f"Error checking relevance: {e}")
            return 0.6
    
    def generate_safe_response(
        self,
        original_response: str,
        issues: List[str],
        confidence: float
    ) -> str:
        """Generate a safer response when hallucination is detected."""
        if confidence < 0.01:
            return """I apologize, but I don't have enough reliable information to answer your question accurately. Please provide more context or try rephrasing your question."""
        
        if confidence < 0.02:
            disclaimer = "\n\n*Note: I have limited confidence in this response. Please verify the information independently.*"
            return original_response + disclaimer
        
        if confidence < 0.03:
            disclaimer = "\n\n*Please note: This response is based on the provided context and may not be complete.*"
            return original_response + disclaimer
        
        return original_response
    
    def create_response_with_sources(
        self,
        response: str,
        sources: List[Dict[str, Any]]
    ) -> str:
        """Add source citations to response for transparency."""
        if not sources:
            return response
        
        citations = []
        for i, source in enumerate(sources, 1):
            filename = source.get('filename', 'Unknown source')
            page = source.get('page', '')
            page_info = f" (Page {page})" if page else ""
            citations.append(f"[{i}] {filename}{page_info}")
        
        sources_text = "\n\nSources:\n" + "\n".join(citations)
        return response + sources_text

# Global instance
hallucination_guard_instance = None

def get_hallucination_guard() -> HallucinationGuard:
    """Get or create hallucination guard instance."""
    global hallucination_guard_instance
    if hallucination_guard_instance is None:
        hallucination_guard_instance = HallucinationGuard()
    return hallucination_guard_instance
