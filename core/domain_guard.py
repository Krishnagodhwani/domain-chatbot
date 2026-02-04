"""
Domain Guard module for validating user queries against the target domain.

Implements multi-layer validation:
1. Fast keyword matching for quick rejection/acceptance
2. LLM-based semantic validation for edge cases
3. Confidence scoring for transparency
"""

import re
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Tuple

from config.settings import DomainConfig
from utils.logger import get_logger


logger = get_logger(__name__)


class ValidationResult(Enum):
    """Enumeration of possible validation results."""
    VALID = "valid"           # Query is within domain
    INVALID = "invalid"       # Query is outside domain
    UNCERTAIN = "uncertain"   # Needs LLM validation


@dataclass
class DomainCheckResult:
    """
    Result of domain validation check.
    
    Attributes:
        is_valid: Whether the query is within the domain
        confidence: Confidence score (0.0 to 1.0)
        method: Validation method used ("keyword", "semantic", "hybrid")
        reason: Explanation of the decision
    """
    is_valid: bool
    confidence: float
    method: str
    reason: str


class DomainGuard:
    """
    Domain Guard class for validating user queries.
    
    Uses a hybrid approach:
    - Fast keyword matching for obvious cases
    - LLM-based semantic validation for edge cases
    - Confidence scoring for decision transparency
    
    Attributes:
        domain_config: Configuration for the target domain
        keyword_match_threshold: Minimum keyword matches for quick acceptance
        confidence_threshold: Minimum confidence for automatic decision
    """
    
    def __init__(
        self,
        domain_config: DomainConfig,
        keyword_match_threshold: int = 1,
        confidence_threshold: float = 0.6
    ):
        """
        Initialize DomainGuard.
        
        Args:
            domain_config: Domain configuration with keywords and description
            keyword_match_threshold: Minimum keyword matches for quick acceptance
            confidence_threshold: Minimum confidence for automatic decision
        """
        self.domain_config = domain_config
        self.keyword_match_threshold = keyword_match_threshold
        self.confidence_threshold = confidence_threshold
        
        # Compile keyword patterns for efficient matching
        self.keyword_patterns = self._compile_keywords()
        
        logger.info(
            f"DomainGuard initialized for '{domain_config.name}' "
            f"with {len(domain_config.keywords)} keywords"
        )
    
    def _compile_keywords(self) -> List[re.Pattern]:
        """
        Compile keyword patterns for efficient matching.
        
        Returns:
            List of compiled regex patterns
        """
        patterns = []
        for keyword in self.domain_config.keywords:
            # Use word boundaries for exact matching
            # Escape special regex characters in keywords
            escaped = re.escape(keyword)
            pattern = re.compile(rf'\b{escaped}\b', re.IGNORECASE)
            patterns.append(pattern)
        return patterns
    
    def _keyword_check(self, query: str) -> Tuple[ValidationResult, float, str]:
        """
        Fast keyword-based domain check.
        
        Args:
            query: User query to validate
            
        Returns:
            Tuple of (validation result, confidence score, reason)
        """
        query_lower = query.lower()
        match_count = 0
        matched_keywords = []
        
        for pattern in self.keyword_patterns:
            if pattern.search(query_lower):
                match_count += 1
                matched_keywords.append(pattern.pattern.replace('\\b', '').replace('\\', ''))
        
        # Calculate confidence based on match density
        query_words = len(query_lower.split())
        confidence = min(match_count / max(query_words * 0.1, 1), 1.0)
        
        logger.debug(
            f"Keyword check: {match_count} matches, confidence={confidence:.2f}"
        )
        
        # Decision logic
        if match_count >= self.keyword_match_threshold:
            return (
                ValidationResult.VALID,
                confidence,
                f"Found {match_count} domain keywords: {', '.join(matched_keywords[:5])}"
            )
        elif match_count == 0:
            # No matches - likely outside domain
            return (
                ValidationResult.UNCERTAIN,
                0.3,
                "No domain keywords found, needs semantic check"
            )
        else:
            # Some matches but below threshold
            return (
                ValidationResult.UNCERTAIN,
                confidence,
                f"Only {match_count} weak keyword matches"
            )
    
    def _semantic_check_prompt(self, query: str) -> str:
        """
        Generate a prompt for LLM-based semantic validation.
        
        Args:
            query: User query to validate
            
        Returns:
            Prompt string for the LLM
        """
        return f"""You are a domain classification expert. Your task is to determine if a user query is related to a specific domain.

DOMAIN: {self.domain_config.name}

DOMAIN DESCRIPTION:
{self.domain_config.description}

DOMAIN KEYWORDS (examples):
{', '.join(self.domain_config.keywords[:20])}

USER QUERY:
"{query}"

INSTRUCTIONS:
1. Analyze if the query is DIRECTLY related to the domain above
2. Consider both explicit keyword matches AND semantic relevance
3. A query about applications, implementations, or related concepts within the domain counts as related
4. A query that only MENTIONS the domain but asks about something else (e.g., "Who invented AI?" asking about history) may NOT be domain-related depending on context
5. Be strict - if unsure, classify as NOT related

RESPOND IN EXACTLY THIS FORMAT:
RELATED: [YES or NO]
CONFIDENCE: [number between 0.0 and 1.0]
REASON: [brief explanation]

Your response:"""

    def validate_with_llm(
        self,
        query: str,
        llm_client
    ) -> DomainCheckResult:
        """
        Validate query using LLM-based semantic analysis.
        
        Args:
            query: User query to validate
            llm_client: LLM client for making validation call
            
        Returns:
            DomainCheckResult with validation details
        """
        prompt = self._semantic_check_prompt(query)
        
        try:
            # Use a simple, fast model call for validation
            response = llm_client.generate_simple(prompt, temperature=0.1)
            
            # Parse response
            is_valid = "RELATED: YES" in response.upper()
            
            # Extract confidence
            confidence_match = re.search(
                r'CONFIDENCE:\s*(0?\.\d+|1\.0|1)',
                response,
                re.IGNORECASE
            )
            confidence = float(confidence_match.group(1)) if confidence_match else 0.5
            
            # Extract reason
            reason_match = re.search(
                r'REASON:\s*(.+?)(?:\n|$)',
                response,
                re.IGNORECASE | re.DOTALL
            )
            reason = reason_match.group(1).strip() if reason_match else "LLM validation"
            
            logger.debug(f"LLM validation: valid={is_valid}, confidence={confidence}")
            
            return DomainCheckResult(
                is_valid=is_valid,
                confidence=confidence,
                method="semantic",
                reason=reason
            )
            
        except Exception as e:
            logger.error(f"LLM validation failed: {e}")
            # Fall back to conservative rejection
            return DomainCheckResult(
                is_valid=False,
                confidence=0.0,
                method="semantic",
                reason=f"Validation error: {str(e)}"
            )
    
    def validate(
        self,
        query: str,
        llm_client=None
    ) -> DomainCheckResult:
        """
        Main validation method with hybrid approach.
        
        First tries fast keyword matching, then falls back to
        LLM validation if uncertain.
        
        Args:
            query: User query to validate
            llm_client: Optional LLM client for semantic validation
            
        Returns:
            DomainCheckResult with validation details
        """
        query = query.strip()
        
        if not query:
            return DomainCheckResult(
                is_valid=False,
                confidence=1.0,
                method="keyword",
                reason="Empty query"
            )
        
        # Step 1: Fast keyword check
        keyword_result, keyword_confidence, keyword_reason = self._keyword_check(query)
        
        if keyword_result == ValidationResult.VALID:
            # High confidence keyword match - accept immediately
            return DomainCheckResult(
                is_valid=True,
                confidence=keyword_confidence,
                method="keyword",
                reason=keyword_reason
            )
        
        if keyword_result == ValidationResult.INVALID:
            # Clear rejection based on keywords
            return DomainCheckResult(
                is_valid=False,
                confidence=keyword_confidence,
                method="keyword",
                reason=keyword_reason
            )
        
        # Step 2: Uncertain - use LLM if available
        if llm_client:
            llm_result = self.validate_with_llm(query, llm_client)
            
            # Combine results
            combined_confidence = (keyword_confidence + llm_result.confidence) / 2
            
            return DomainCheckResult(
                is_valid=llm_result.is_valid,
                confidence=combined_confidence,
                method="hybrid",
                reason=f"Keyword: {keyword_reason} | LLM: {llm_result.reason}"
            )
        
        # No LLM available - make conservative decision
        return DomainCheckResult(
            is_valid=False,
            confidence=keyword_confidence,
            method="keyword",
            reason=f"Uncertain match: {keyword_reason}. No LLM for validation."
        )
    
    def get_rejection_message(self) -> str:
        """
        Get the standard rejection message for out-of-domain queries.
        
        Returns:
            Formatted rejection message
        """
        return (
            f"⚠️ I am a domain-specific assistant and can only answer questions "
            f"related to **{self.domain_config.name}**.\n\n"
            f"Your question appears to be outside my area of expertise. "
            f"Please ask me about topics within {self.domain_config.name}.\n\n"
            f"Type 'help' to see what kinds of questions I can answer!"
        )
