"""
Tests for the logger module.
"""

import sys
import os
import json
import unittest
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.logger import RouteLogger

class TestRouteLogger(unittest.TestCase):
    """Test cases for RouteLogger."""
    
    def setUp(self):
        """Set up test fixtures with temporary file."""
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False)
        self.logger = RouteLogger(self.temp_file.name)
    
    def tearDown(self):
        """Clean up temporary file."""
        self.temp_file.close()
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_log_entry_creation(self):
        """Test creating a log entry."""
        self.logger.log_entry(
            intent="code",
            confidence=0.95,
            user_message="test message",
            final_response="test response",
            metadata={"test": True}
        )
        
        # Read the log
        logs = self.logger.read_logs()
        self.assertEqual(len(logs), 1)
        
        entry = logs[0]
        self.assertEqual(entry["intent"], "code")
        self.assertEqual(entry["confidence"], 0.95)
        self.assertEqual(entry["user_message"], "test message")
        self.assertEqual(entry["final_response"], "test response")
        self.assertEqual(entry["metadata"]["test"], True)
        self.assertIn("timestamp", entry)
    
    def test_log_multiple_entries(self):
        """Test logging multiple entries."""
        for i in range(5):
            self.logger.log_entry(
                intent=f"intent_{i}",
                confidence=0.5 + i*0.1,
                user_message=f"msg_{i}",
                final_response=f"resp_{i}"
            )
        
        logs = self.logger.read_logs()
        self.assertEqual(len(logs), 5)
        
        for i, entry in enumerate(logs):
            self.assertEqual(entry["intent"], f"intent_{i}")
    
    def test_log_without_metadata(self):
        """Test logging without metadata."""
        self.logger.log_entry(
            intent="code",
            confidence=0.95,
            user_message="test",
            final_response="response"
        )
        
        logs = self.logger.read_logs()
        entry = logs[0]
        
        self.assertIn("metadata", entry)
        self.assertEqual(entry["metadata"], {})
    
    def test_read_logs_limit(self):
        """Test reading logs with limit."""
        for i in range(10):
            self.logger.log_entry(
                intent=f"intent_{i}",
                confidence=0.5,
                user_message=f"msg_{i}",
                final_response=f"resp_{i}"
            )
        
        # Read with limit
        logs = self.logger.read_logs(limit=3)
        self.assertEqual(len(logs), 3)
    
    def test_log_file_creation(self):
        """Test that log file is created."""
        self.logger.log_entry(
            intent="test",
            confidence=1.0,
            user_message="test",
            final_response="test"
        )
        
        self.assertTrue(os.path.exists(self.temp_file.name))
        
        # Just check that file exists and has content
        with open(self.temp_file.name, 'r') as f:
            content = f.read().strip()
            self.assertTrue(len(content) > 0)
    
    def test_log_json_validity(self):
        """Test that each log line is valid JSON."""
        for i in range(3):
            self.logger.log_entry(
                intent=f"intent_{i}",
                confidence=0.5,
                user_message=f"msg_{i}",
                final_response=f"resp_{i}"
            )
        
        with open(self.temp_file.name, 'r') as f:
            for line in f:
                line = line.strip()
                if line:  # Skip empty lines
                    try:
                        json.loads(line)
                    except json.JSONDecodeError:
                        self.fail(f"Invalid JSON: {line}")

if __name__ == '__main__':
    unittest.main()