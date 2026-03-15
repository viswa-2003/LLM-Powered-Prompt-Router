import re
from typing import Dict, Any, List, Optional
import json

def validate_json_response(response: Dict[str, Any]) -> bool:
    """
    Validate that the JSON response has required keys and correct types.
    
    Args:
        response: Parsed JSON response from classifier
        
    Returns:
        True if valid, False otherwise
    """
    required_keys = {"intent", "confidence"}
    
    # Check if all required keys exist
    if not all(key in response for key in required_keys):
        return False
    
    # Check types
    if not isinstance(response["intent"], str):
        return False
    
    if not isinstance(response["confidence"], (int, float)):
        return False
    
    return True

def detect_manual_override(message: str) -> Optional[str]:
    """
    Detect if user manually specified intent with @ prefix.
    
    Args:
        message: User message
        
    Returns:
        Intent label if manual override detected, None otherwise
    """
    # Pattern: @code, @data, @writing, @career at start of message
    pattern = r'^@(code|data|writing|career)\s+(.*)'
    match = re.match(pattern, message, re.IGNORECASE)
    
    if match:
        return match.group(1).lower(), match.group(2)
    return None, message

def truncate_message(message: str, max_length: int = 1000) -> str:
    """Truncate long messages for logging."""
    if len(message) <= max_length:
        return message
    return message[:max_length] + "..."