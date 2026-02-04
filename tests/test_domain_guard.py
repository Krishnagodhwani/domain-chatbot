"""
Unit tests for the DomainGuard module.

Tests domain validation logic including:
- Keyword matching
- Semantic validation
- Confidence scoring
- Edge cases
"""

import unittest
from unittest.mock import Mock, MagicMock

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import DomainConfig
from core.domain_guard import DomainGuard, DomainCheckResult, ValidationResult


class TestDomainGuard(unittest.TestCase):
    """Test cases for DomainGuard class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a test domain config
        self.test_domain = DomainConfig(
            name="Test Technology",
            keywords=(
                "python", "programming", "code", "algorithm",
                "data structure", "software", "development"
            ),
            description="Test domain about programming and software development."
        )
        
        self.guard = DomainGuard(self.test_domain)
    
    def test_keyword_match_single(self):
        """Test single keyword matching."""
        result = self.guard._keyword_check("How do I write python code?")
        
        self.assertEqual(result[0], ValidationResult.VALID)
        self.assertGreater(result[1], 0.5)  # Should have decent confidence
    
    def test_keyword_match_multiple(self):
        """Test multiple keyword matching."""
        result = self.guard._keyword_check(
            "What python data structure should I use for this algorithm?"
        )
        
        self.assertEqual(result[0], ValidationResult.VALID)
        self.assertGreater(result[1], 0.7)  # Higher confidence with more matches
    
    def test_keyword_no_match(self):
        """Test query with no domain keywords."""
        result = self.guard._keyword_check(
            "What is the weather like today?"
        )
        
        self.assertEqual(result[0], ValidationResult.UNCERTAIN)
        self.assertLess(result[1], 0.5)  # Low confidence
    
    def test_case_insensitive_matching(self):
        """Test that keyword matching is case insensitive."""
        result1 = self.guard._keyword_check("What is PYTHON?")
        result2 = self.guard._keyword_check("What is python?")
        result3 = self.guard._keyword_check("What is Python?")
        
        # All should be valid
        self.assertEqual(result1[0], ValidationResult.VALID)
        self.assertEqual(result2[0], ValidationResult.VALID)
        self.assertEqual(result3[0], ValidationResult.VALID)
    
    def test_partial_word_no_match(self):
        """Test that partial words don't match."""
        result = self.guard._keyword_check("I love pythons at the zoo")
        
        # "pythons" should NOT match "python" keyword
        # This tests word boundary matching
        self.assertEqual(result[0], ValidationResult.UNCERTAIN)
    
    def test_empty_query(self):
        """Test validation of empty query."""
        result = self.guard.validate("")
        
        self.assertFalse(result.is_valid)
        self.assertEqual(result.confidence, 1.0)
    
    def test_whitespace_only_query(self):
        """Test validation of whitespace-only query."""
        result = self.guard.validate("   \n\t  ")
        
        self.assertFalse(result.is_valid)
    
    def test_validate_with_llm_accept(self):
        """Test LLM validation when query is accepted."""
        # Mock LLM client
        mock_llm = Mock()
        mock_llm.generate_simple.return_value = """
        RELATED: YES
        CONFIDENCE: 0.85
        REASON: The query is clearly about programming
        """
        
        result = self.guard.validate_with_llm(
            "How does object oriented programming work?",
            mock_llm
        )
        
        self.assertTrue(result.is_valid)
        self.assertAlmostEqual(result.confidence, 0.85, places=2)
        self.assertEqual(result.method, "semantic")
    
    def test_validate_with_llm_reject(self):
        """Test LLM validation when query is rejected."""
        # Mock LLM client
        mock_llm = Mock()
        mock_llm.generate_simple.return_value = """
        RELATED: NO
        CONFIDENCE: 0.92
        REASON: This is about cooking, not programming
        """
        
        result = self.guard.validate_with_llm(
            "How do I bake a cake?",
            mock_llm
        )
        
        self.assertFalse(result.is_valid)
        self.assertAlmostEqual(result.confidence, 0.92, places=2)
    
    def test_validate_with_llm_error(self):
        """Test LLM validation when API fails."""
        # Mock LLM client that raises exception
        mock_llm = Mock()
        mock_llm.generate_simple.side_effect = Exception("API Error")
        
        result = self.guard.validate_with_llm(
            "Some query",
            mock_llm
        )
        
        self.assertFalse(result.is_valid)
        self.assertEqual(result.confidence, 0.0)
        self.assertIn("error", result.reason.lower())
    
    def test_hybrid_validation_keyword_confident(self):
        """Test that confident keyword matches skip LLM."""
        # No LLM provided - should still work with keywords
        result = self.guard.validate("How do I learn python programming?")
        
        self.assertTrue(result.is_valid)
        self.assertEqual(result.method, "keyword")
    
    def test_hybrid_validation_uncertain_with_llm(self):
        """Test hybrid validation when keyword is uncertain."""
        mock_llm = Mock()
        mock_llm.generate_simple.return_value = "RELATED: YES\nCONFIDENCE: 0.8\nREASON: Test"
        
        # Query with no clear keywords
        result = self.guard.validate("Tell me about coding best practices", mock_llm)
        
        # Should use hybrid method
        self.assertEqual(result.method, "hybrid")
    
    def test_rejection_message(self):
        """Test rejection message formatting."""
        message = self.guard.get_rejection_message()
        
        self.assertIn(self.test_domain.name, message)
        self.assertIn("⚠️", message)  # Warning emoji
        self.assertIn("help", message.lower())


class TestDomainCheckResult(unittest.TestCase):
    """Test cases for DomainCheckResult dataclass."""
    
    def test_result_creation(self):
        """Test creating a DomainCheckResult."""
        result = DomainCheckResult(
            is_valid=True,
            confidence=0.85,
            method="keyword",
            reason="Found matching keywords"
        )
        
        self.assertTrue(result.is_valid)
        self.assertEqual(result.confidence, 0.85)
        self.assertEqual(result.method, "keyword")
        self.assertEqual(result.reason, "Found matching keywords")


class TestDifferentDomains(unittest.TestCase):
    """Test DomainGuard with different domain configurations."""
    
    def test_finance_domain(self):
        """Test with Finance domain keywords."""
        finance_domain = DomainConfig(
            name="Finance",
            keywords=("stock", "bond", "investment", "trading", "portfolio"),
            description="Finance and investment domain"
        )
        
        guard = DomainGuard(finance_domain)
        
        result = guard._keyword_check("What stocks should I invest in?")
        self.assertEqual(result[0], ValidationResult.VALID)
        
        result = guard._keyword_check("How do neural networks work?")
        self.assertEqual(result[0], ValidationResult.UNCERTAIN)
    
    def test_medical_domain(self):
        """Test with Medical domain keywords."""
        medical_domain = DomainConfig(
            name="Medicine",
            keywords=("disease", "symptom", "diagnosis", "treatment", "medication"),
            description="Medical and healthcare domain"
        )
        
        guard = DomainGuard(medical_domain)
        
        result = guard._keyword_check("What are the symptoms of flu?")
        self.assertEqual(result[0], ValidationResult.VALID)
        
        result = guard._keyword_check("How do I file taxes?")
        self.assertEqual(result[0], ValidationResult.UNCERTAIN)


def run_tests():
    """Run all tests."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestDomainGuard))
    suite.addTests(loader.loadTestsFromTestCase(TestDomainCheckResult))
    suite.addTests(loader.loadTestsFromTestCase(TestDifferentDomains))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
