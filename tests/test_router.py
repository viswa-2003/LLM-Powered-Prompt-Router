"""
Tests for the prompt router module.
"""

import sys
import os
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.router import PromptRouter
from app.prompts import SYSTEM_PROMPTS

class TestPromptRouter(unittest.TestCase):
    """Test cases for PromptRouter."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.router = PromptRouter(api_key="dummy_key", mock_mode=True)
    
    def test_route_to_code_expert(self):
        """Test routing to code expert."""
        intent = {"intent": "code", "confidence": 0.95}
        response = self.router.route_and_respond("test message", intent)
        
        # Should get code response
        self.assertIsNotNone(response)
        # Check for code-related content
        self.assertTrue(
            "python" in response.lower() or 
            "code" in response.lower() or
            "sort" in response.lower()
        )
    
    def test_route_to_data_expert(self):
        """Test routing to data expert."""
        intent = {"intent": "data", "confidence": 0.95}
        response = self.router.route_and_respond("test message", intent)
        
        # Should get data response
        self.assertIsNotNone(response)
        self.assertTrue(
            "average" in response.lower() or 
            "data" in response.lower() or
            "statistical" in response.lower()
        )
    
    def test_route_to_writing_expert(self):
        """Test routing to writing expert."""
        intent = {"intent": "writing", "confidence": 0.95}
        response = self.router.route_and_respond("test message", intent)
        
        # Should get writing response - check for common writing advice terms
        self.assertIsNotNone(response)
        self.assertTrue(
            "paragraph" in response.lower() or 
            "sentence" in response.lower() or
            "writing" in response.lower() or
            "improve" in response.lower()
        )
    
    def test_route_to_career_expert(self):
        """Test routing to career expert."""
        intent = {"intent": "career", "confidence": 0.95}
        response = self.router.route_and_respond("test message", intent)
        
        # Should get career response
        self.assertIsNotNone(response)
        self.assertTrue(
            "career" in response.lower() or 
            "job" in response.lower() or
            "interview" in response.lower()
        )
    
    def test_route_to_unclear(self):
        """Test routing for unclear intent."""
        intent = {"intent": "unclear", "confidence": 0.3}
        response = self.router.route_and_respond("test message", intent)
        
        # Should get clarification question
        self.assertIsNotNone(response)
        self.assertIn("clarify", response.lower())
    
    def test_confidence_threshold_low(self):
        """Test low confidence triggers unclear."""
        router = PromptRouter(api_key="dummy", mock_mode=True, confidence_threshold=0.7)
        
        # Below threshold
        intent = {"intent": "code", "confidence": 0.5}
        response = router.route_and_respond("test", intent)
        
        # Should treat as unclear
        self.assertIn("clarify", response.lower())
    
    def test_confidence_threshold_high(self):
        """Test high confidence routes correctly."""
        router = PromptRouter(api_key="dummy", mock_mode=True, confidence_threshold=0.7)
        
        # Above threshold
        intent = {"intent": "code", "confidence": 0.9}
        response = router.route_and_respond("test", intent)
        
        # Should route to code
        self.assertIsNotNone(response)
    
    def test_missing_intent_handling(self):
        """Test handling of missing intent."""
        intent = {"confidence": 0.9}  # missing intent key
        response = self.router.route_and_respond("test", intent)
        
        # Should default to unclear
        self.assertIn("clarify", response.lower())
    
    def test_invalid_intent_handling(self):
        """Test handling of invalid intent value."""
        intent = {"intent": "invalid", "confidence": 0.9}
        response = self.router.route_and_respond("test", intent)
        
        # Should default to unclear
        self.assertIn("clarify", response.lower())
    
    def test_system_prompt_selection(self):
        """Test correct system prompt selection."""
        for intent_name in ["code", "data", "writing", "career", "unclear"]:
            prompt = SYSTEM_PROMPTS.get(intent_name)
            self.assertIsNotNone(prompt)
            self.assertIsInstance(prompt, str)
            self.assertGreater(len(prompt), 20)
    
    def test_mock_responses_available(self):
        """Test that mock responses exist for all intents."""
        for intent_name in ["code", "data", "writing", "career", "unclear"]:
            response = self.router.mock_responses.get(intent_name)
            self.assertIsNotNone(response)
            self.assertIsInstance(response, str)
            self.assertGreater(len(response), 50)

if __name__ == '__main__':
    unittest.main()