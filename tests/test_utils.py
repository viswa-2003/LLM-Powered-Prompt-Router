"""
Tests for utility functions.
"""

import sys
import os
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.utils import validate_json_response, detect_manual_override, truncate_message

class TestUtils(unittest.TestCase):
    """Test cases for utility functions."""
    
    def test_validate_json_response_valid(self):
        """Test validation of valid JSON responses."""
        valid_cases = [
            {"intent": "code", "confidence": 0.95},
            {"intent": "data", "confidence": 0.5},
            {"intent": "writing", "confidence": 0.0},
            {"intent": "career", "confidence": 1.0},
            {"intent": "unclear", "confidence": 0.3},
        ]
        
        for case in valid_cases:
            self.assertTrue(validate_json_response(case))
    
    def test_validate_json_response_invalid(self):
        """Test validation of invalid JSON responses."""
        invalid_cases = [
            {},  # empty
            {"intent": "code"},  # missing confidence
            {"confidence": 0.95},  # missing intent
            {"intent": 123, "confidence": 0.95},  # intent not string
            {"intent": "code", "confidence": "high"},  # confidence not number
        ]
        
        for case in invalid_cases:
            self.assertFalse(validate_json_response(case))
    
    def test_detect_manual_override(self):
        """Test manual override detection."""
        test_cases = [
            ("@code fix this bug", ("code", "fix this bug")),
            ("@data analyze numbers", ("data", "analyze numbers")),
            ("@writing help me", ("writing", "help me")),
            ("@career interview tips", ("career", "interview tips")),
            ("@CODE uppercase", ("code", "uppercase")),
            ("@Code mixed case", ("code", "mixed case")),
            ("no override here", (None, "no override here")),
            ("@code   multiple spaces", ("code", "multiple spaces")),
            # These should not be treated as valid overrides (no text after)
            ("@code", (None, "@code")),
            ("@data", (None, "@data")),
            ("@writing", (None, "@writing")),
            ("@career", (None, "@career")),
        ]
        
        for message, expected in test_cases:
            intent, clean = detect_manual_override(message)
            self.assertEqual((intent, clean), expected)
    
    def test_truncate_message(self):
        """Test message truncation."""
        # Short message - no truncation
        short = "short message"
        self.assertEqual(truncate_message(short, max_length=20), short)
        
        # Long message - truncate
        long_msg = "x" * 100
        truncated = truncate_message(long_msg, max_length=50)
        self.assertTrue(len(truncated) <= 53)  # 50 chars + "..."
        self.assertTrue(truncated.endswith("..."))
        
        # Exactly at limit
        exact = "x" * 50
        self.assertEqual(truncate_message(exact, max_length=50), exact)
        
        # Empty message
        self.assertEqual(truncate_message("", max_length=50), "")
        
        # Custom max length
        msg = "test message"
        truncated = truncate_message(msg, max_length=4)
        self.assertEqual(truncated, "test...")

if __name__ == '__main__':
    unittest.main()