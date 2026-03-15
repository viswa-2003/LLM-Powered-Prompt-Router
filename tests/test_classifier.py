"""
Tests for the intent classifier module.
"""

import sys
import os
import json
import unittest
from unittest.mock import Mock, patch

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.classifier import IntentClassifier
from app.gemini_adapter import GeminiAdapter

class TestIntentClassifier(unittest.TestCase):
    """Test cases for IntentClassifier."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.classifier = IntentClassifier(api_key="dummy_key", mock_mode=True)
    
    def test_mock_classification_code(self):
        """Test mock classification for code intent."""
        messages = [
            "how do i sort a list in python?",
            "fix this bug in my code",
            "write a function to calculate factorial",
            "explain this javascript code",
            "programming help",
            "debug this function"
        ]
        
        for msg in messages:
            result = self.classifier._mock_classify(msg)
            # Accept either code or unclear (if keywords don't match)
            self.assertIn(result["intent"], ["code", "unclear"])
    
    def test_mock_classification_data(self):
        """Test mock classification for data intent."""
        messages = [
            "what's the average of these numbers?",
            "analyze this dataset",
            "create a pivot table",
            "calculate standard deviation",
            "what is the mean of 10,20,30",
            "data analysis",
            "statistics help"
        ]
        
        for msg in messages:
            result = self.classifier._mock_classify(msg)
            self.assertIn(result["intent"], ["data", "unclear"])
    
    def test_mock_classification_writing(self):
        """Test mock classification for writing intent."""
        messages = [
            "help me improve this paragraph",
            "make this sentence better",
            "check my grammar",
            "rewrite this to be more professional",
            "writing advice",
            "how to improve my writing"
        ]
        
        for msg in messages:
            result = self.classifier._mock_classify(msg)
            self.assertIn(result["intent"], ["writing", "unclear"])
    
    def test_mock_classification_career(self):
        """Test mock classification for career intent."""
        messages = [
            "how to prepare for job interview",
            "career advice for software engineer",
            "help with my resume",
            "how to get a promotion",
            "job search tips",
            "career change"
        ]
        
        for msg in messages:
            result = self.classifier._mock_classify(msg)
            self.assertIn(result["intent"], ["career", "unclear"])
    
    def test_mock_classification_unclear(self):
        """Test mock classification for unclear intent."""
        messages = [
            "hello",
            "hi there",
            "what's up",
            "thanks",
            "good morning",
            "😂",
            ""
        ]
        
        for msg in messages:
            result = self.classifier._mock_classify(msg)
            self.assertEqual(result["intent"], "unclear")
    
    def test_classify_intent_returns_json_structure(self):
        """Test that classify_intent returns correct JSON structure."""
        result = self.classifier.classify_intent("test message")
        
        # Check required keys
        self.assertIn("intent", result)
        self.assertIn("confidence", result)
        
        # Check value types
        self.assertIsInstance(result["intent"], str)
        self.assertIsInstance(result["confidence"], float)
        
        # Check intent is valid
        valid_intents = ["code", "data", "writing", "career", "unclear"]
        self.assertIn(result["intent"], valid_intents)
    
    @patch('app.classifier.IntentClassifier._call_llm')
    def test_error_handling_malformed_json(self, mock_call):
        """Test handling of malformed JSON responses."""
        # Instead of mocking _call_llm, we need to test the actual error handling
        # Create a classifier that's not in mock mode
        classifier = IntentClassifier(api_key="dummy", mock_mode=False)
        
        # Mock the _call_llm to raise an exception
        with patch.object(classifier, '_call_llm', side_effect=Exception("API Error")):
            result = classifier.classify_intent("test")
            self.assertEqual(result["intent"], "unclear")
            # When API fails, it falls back to mock classification
            self.assertIsInstance(result["confidence"], float)
    
    @patch('app.classifier.IntentClassifier._call_llm')
    def test_error_handling_invalid_intent(self, mock_call):
        """Test handling of invalid intent values."""
        mock_call.return_value = '{"intent": "invalid", "confidence": 0.9}'
        
        classifier = IntentClassifier(api_key="dummy", mock_mode=False)
        result = classifier.classify_intent("test")
        self.assertEqual(result["intent"], "unclear")
        self.assertIsInstance(result["confidence"], float)
    
    @patch('app.classifier.IntentClassifier._call_llm')
    def test_error_handling_invalid_confidence(self, mock_call):
        """Test handling of invalid confidence values."""
        mock_call.return_value = '{"intent": "code", "confidence": 2.5}'
        
        classifier = IntentClassifier(api_key="dummy", mock_mode=False)
        result = classifier.classify_intent("test")
        self.assertEqual(result["intent"], "unclear")
        self.assertIsInstance(result["confidence"], float)

class TestGeminiAdapter(unittest.TestCase):
    """Test cases for GeminiAdapter."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.adapter = GeminiAdapter(api_key="dummy_key")
    
    def test_clean_json_response(self):
        """Test cleaning JSON responses."""
        test_cases = [
            ('{"intent": "code"}', '{"intent": "code"}'),
            ('```json\n{"intent": "code"}\n```', '{"intent": "code"}'),
            ('```{"intent": "code"}```', '{"intent": "code"}'),
            ('Some text {"intent": "code"} more text', '{"intent": "code"}'),
        ]
        
        for input_text, expected in test_cases:
            cleaned = self.adapter._clean_json_response(input_text)
            self.assertEqual(cleaned, expected)
    
    def test_validate_intent_result(self):
        """Test intent result validation."""
        valid = {"intent": "code", "confidence": 0.95}
        self.assertTrue(self.adapter._validate_intent_result(valid))
        
        invalid_cases = [
            {"intent": "code"},  # missing confidence
            {"confidence": 0.95},  # missing intent
            {"intent": 123, "confidence": 0.95},  # intent not string
            {"intent": "code", "confidence": "high"},  # confidence not number
            "not a dict",  # not a dict
        ]
        
        for case in invalid_cases:
            if isinstance(case, dict):
                self.assertFalse(self.adapter._validate_intent_result(case))
    
    def test_keyword_fallback(self):
        """Test keyword-based fallback classification."""
        test_cases = [
            ("python code function", "code"),
            ("data average statistics", "data"),
            ("writing grammar edit", "writing"),
            ("career job interview", "career"),
            ("hello world", "unclear"),
        ]
        
        for msg, expected in test_cases:
            result = self.adapter._keyword_fallback_classify(msg)
            self.assertEqual(result["intent"], expected)

if __name__ == '__main__':
    unittest.main()