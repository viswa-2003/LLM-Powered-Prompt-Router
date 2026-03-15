
import json
import logging
import os
from typing import Dict, Any
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from openai import RateLimitError, APIError
from .prompts import CLASSIFIER_PROMPT
from .utils import validate_json_response

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IntentClassifier:
    """Handles intent classification using LLM with mock mode for testing."""
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo", 
                 temperature: float = 0.3, max_tokens: int = 150,
                 mock_mode: bool = False):
        self.mock_mode = mock_mode or os.getenv("MOCK_MODE", "false").lower() == "true"
        
        if not self.mock_mode:
            self.client = OpenAI(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        logger.info(f"IntentClassifier initialized with mock_mode={self.mock_mode}")
    
    def _mock_classify(self, message: str) -> Dict[str, Any]:
        """Mock classification for testing without API calls."""
        message_lower = message.lower()
        
        # Simple keyword-based classification
        if any(word in message_lower for word in ['python', 'code', 'function', 'bug', 'sort', 'list', 'programming']):
            return {"intent": "code", "confidence": 0.85}
        elif any(word in message_lower for word in ['data', 'average', 'numbers', 'statistics', 'pivot', 'chart']):
            return {"intent": "data", "confidence": 0.82}
        elif any(word in message_lower for word in ['write', 'paragraph', 'sentence', 'essay', 'grammar', 'verbose']):
            return {"intent": "writing", "confidence": 0.88}
        elif any(word in message_lower for word in ['career', 'job', 'interview', 'resume', 'cover letter']):
            return {"intent": "career", "confidence": 0.84}
        else:
            return {"intent": "unclear", "confidence": 0.45}
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        retry=retry_if_exception_type((RateLimitError, APIError))
    )
    def _call_llm(self, prompt: str) -> str:
        """Make API call to LLM with retry logic."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a classifier that only returns JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                response_format={"type": "json_object"}
            )
            return response.choices[0].message.content
        except RateLimitError as e:
            logger.error(f"Rate limit or quota error: {str(e)}")
            logger.info("Switching to mock mode due to API limits")
            self.mock_mode = True
            raise
        except Exception as e:
            logger.error(f"LLM API call failed: {str(e)}")
            raise
    
    def classify_intent(self, message: str) -> Dict[str, Any]:
        """
        Classify user intent from message.
        
        Args:
            message: User input message
            
        Returns:
            Dictionary with 'intent' and 'confidence' keys
        """
        # Use mock mode if enabled or if API failed
        if self.mock_mode:
            logger.info("Using mock classification")
            return self._mock_classify(message)
        
        try:
            # Format prompt with user message
            prompt = CLASSIFIER_PROMPT.format(message=message)
            
            # Get LLM response
            response_text = self._call_llm(prompt)
            
            # Parse JSON response
            result = json.loads(response_text)
            
            # Validate response structure
            if not validate_json_response(result):
                logger.warning(f"Invalid JSON response structure: {result}")
                return {"intent": "unclear", "confidence": 0.0}
            
            # Validate intent is one of allowed values
            allowed_intents = ["code", "data", "writing", "career", "unclear"]
            if result.get("intent") not in allowed_intents:
                logger.warning(f"Invalid intent value: {result.get('intent')}")
                return {"intent": "unclear", "confidence": 0.0}
            
            # Validate confidence is between 0 and 1
            confidence = result.get("confidence", 0.0)
            if not isinstance(confidence, (int, float)) or confidence < 0 or confidence > 1:
                logger.warning(f"Invalid confidence value: {confidence}")
                return {"intent": "unclear", "confidence": 0.0}
            
            return {
                "intent": result["intent"],
                "confidence": float(confidence)
            }
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {str(e)}")
            return {"intent": "unclear", "confidence": 0.0}
        except Exception as e:
            logger.error(f"Unexpected error in classification: {str(e)}")
            # Switch to mock mode for future requests
            self.mock_mode = True
            return self._mock_classify(message)