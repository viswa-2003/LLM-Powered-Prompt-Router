"""
Integration tests for the complete system.
"""

import sys
import os
import unittest
import tempfile
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import PromptRouterService
from app.logger import RouteLogger

class TestIntegration(unittest.TestCase):
    """Integration tests for the complete pipeline."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Use mock mode for tests
        with patch.dict('os.environ', {'MOCK_MODE': 'true'}):
            self.service = PromptRouterService()
        
        # Use temporary log file
        self.temp_log = tempfile.NamedTemporaryFile(delete=False)
        self.service.logger = RouteLogger(self.temp_log.name)
    
    def tearDown(self):
        """Clean up temporary files."""
        self.temp_log.close()
        if os.path.exists(self.temp_log.name):
            os.unlink(self.temp_log.name)
    
    def test_code_query_pipeline(self):
        """Test complete pipeline for code query."""
        message = "how do i sort a list in python?"
        response = self.service.process_message(message)
        
        # Verify response
        self.assertIsNotNone(response)
        self.assertGreater(len(response), 50)
        self.assertIn("python", response.lower())
        self.assertIn("sort", response.lower())
        
        # Verify log was written
        logs = self.service.logger.read_logs()
        self.assertGreater(len(logs), 0)
        
        latest = logs[-1]
        self.assertEqual(latest["user_message"], message)
        self.assertEqual(latest["final_response"], response)
    
    def test_data_query_pipeline(self):
        """Test complete pipeline for data query."""
        message = "what's the average of 10, 20, 30, 40, 50?"
        response = self.service.process_message(message)
        
        self.assertIsNotNone(response)
        self.assertGreater(len(response), 50)
    
    def test_writing_query_pipeline(self):
        """Test complete pipeline for writing query."""
        message = "help me improve this paragraph"
        response = self.service.process_message(message)
        
        self.assertIsNotNone(response)
        self.assertGreater(len(response), 50)
    
    def test_career_query_pipeline(self):
        """Test complete pipeline for career query."""
        message = "how to prepare for job interview?"
        response = self.service.process_message(message)
        
        self.assertIsNotNone(response)
        self.assertGreater(len(response), 50)
    
    def test_unclear_query_pipeline(self):
        """Test complete pipeline for unclear query."""
        message = "hello"
        response = self.service.process_message(message)
        
        self.assertIsNotNone(response)
        self.assertIn("clarify", response.lower())
        self.assertIn("coding", response.lower())
        self.assertIn("data", response.lower())
    
    def test_manual_override_pipeline(self):
        """Test manual override functionality."""
        message = "@code fix this bug"
        response = self.service.process_message(message)
        
        self.assertIsNotNone(response)
        # Should get code response even if message is ambiguous
    
    def test_empty_message_pipeline(self):
        """Test empty message handling."""
        message = ""
        response = self.service.process_message(message)
        
        # Should handle gracefully
        self.assertIsNotNone(response)
    
    def test_very_long_message_pipeline(self):
        """Test very long message handling."""
        message = "x" * 1000
        response = self.service.process_message(message)
        
        # Should handle gracefully
        self.assertIsNotNone(response)
    
    def test_logging_integration(self):
        """Test that logging works end-to-end."""
        test_messages = [
            "how do i sort a list?",
            "analyze this data",
            "help with writing",
            "career advice",
            "hello"
        ]
        
        for msg in test_messages:
            self.service.process_message(msg)
        
        # Check logs
        logs = self.service.logger.read_logs()
        self.assertEqual(len(logs), len(test_messages))
        
        # Verify each log has required fields
        for log in logs:
            self.assertIn("timestamp", log)
            self.assertIn("intent", log)
            self.assertIn("confidence", log)
            self.assertIn("user_message", log)
            self.assertIn("final_response", log)

if __name__ == '__main__':
    unittest.main()