"""
Tests for system prompts.
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.prompts import SYSTEM_PROMPTS, CLASSIFIER_PROMPT

class TestPrompts(unittest.TestCase):
    """Test cases for system prompts."""
    
    def test_required_prompts_exist(self):
        """Test that all required prompts exist."""
        required_intents = ["code", "data", "writing", "career", "unclear"]
        
        for intent in required_intents:
            self.assertIn(intent, SYSTEM_PROMPTS)
            self.assertIsNotNone(SYSTEM_PROMPTS[intent])
            self.assertIsInstance(SYSTEM_PROMPTS[intent], str)
    
    def test_prompt_length(self):
        """Test that prompts have reasonable length."""
        min_length = 50  # At least 50 characters
        max_length = 1000  # At most 1000 characters
        
        for intent, prompt in SYSTEM_PROMPTS.items():
            self.assertGreaterEqual(len(prompt), min_length,
                                   f"Prompt for {intent} is too short")
            self.assertLessEqual(len(prompt), max_length,
                                f"Prompt for {intent} is too long")
    
    def test_prompt_uniqueness(self):
        """Test that prompts are distinct."""
        prompts = list(SYSTEM_PROMPTS.values())
        
        # Check that no two prompts are identical
        for i in range(len(prompts)):
            for j in range(i+1, len(prompts)):
                self.assertNotEqual(prompts[i], prompts[j],
                                   f"Prompts {i} and {j} are identical")
    
    def test_code_prompt_content(self):
        """Test code prompt has expected elements."""
        prompt = SYSTEM_PROMPTS["code"].lower()
        
        expected_terms = ["code", "programmer", "production", "error handling"]
        for term in expected_terms:
            self.assertIn(term, prompt)
    
    def test_data_prompt_content(self):
        """Test data prompt has expected elements."""
        prompt = SYSTEM_PROMPTS["data"].lower()
        
        expected_terms = ["data", "analyst", "statistical", "visualization"]
        for term in expected_terms:
            self.assertIn(term, prompt)
    
    def test_writing_prompt_content(self):
        """Test writing prompt has expected elements."""
        prompt = SYSTEM_PROMPTS["writing"].lower()
        
        expected_terms = ["writing", "coach", "feedback", "improve"]
        for term in expected_terms:
            self.assertIn(term, prompt)
    
    def test_career_prompt_content(self):
        """Test career prompt has expected elements."""
        prompt = SYSTEM_PROMPTS["career"].lower()
        
        expected_terms = ["career", "advisor", "goals", "actionable"]
        for term in expected_terms:
            self.assertIn(term, prompt)
    
    def test_unclear_prompt_content(self):
        """Test unclear prompt has expected elements."""
        prompt = SYSTEM_PROMPTS["unclear"].lower()
        
        expected_terms = ["clarify", "help", "coding", "data", "writing", "career"]
        for term in expected_terms:
            self.assertIn(term, prompt)
    
    def test_classifier_prompt_format(self):
        """Test classifier prompt can be formatted."""
        formatted = CLASSIFIER_PROMPT.format(message="test message")
        self.assertIn("test message", formatted)
        self.assertIn("intent", formatted.lower())
        self.assertIn("confidence", formatted.lower())

if __name__ == '__main__':
    unittest.main()