import logging
from typing import Dict, Any, Optional
from openai import OpenAI
from .prompts import SYSTEM_PROMPTS

logger = logging.getLogger(__name__)

class PromptRouter:
    """Routes classified intents to appropriate expert personas."""
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo",
                 temperature: float = 0.7, max_tokens: int = 500,
                 confidence_threshold: float = 0.7,
                 mock_mode: bool = False):
        self.mock_mode = mock_mode
        if not mock_mode:
            self.client = OpenAI(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.confidence_threshold = confidence_threshold
        self.system_prompts = SYSTEM_PROMPTS
        
        # Mock responses for testing
        self.mock_responses = {
            "code": "Here's how to sort a list in Python:\n\n```python\n# Using sorted() function\nmy_list = [3, 1, 4, 1, 5, 9, 2]\nsorted_list = sorted(my_list)  # Returns new sorted list\n\n# Using list.sort() method\nmy_list.sort()  # Sorts in-place\n\n# For objects, use key parameter\nstudents = [('John', 20), ('Jane', 22), ('Bob', 19)]\nsorted_students = sorted(students, key=lambda x: x[1])  # Sort by age\n```",
            
            "data": "Based on the numbers provided (12, 45, 23, 67, 34):\n\n- **Mean (Average)**: 36.2\n- **Median**: 34\n- **Range**: 55 (67-12)\n- **Standard Deviation**: ~20.1\n\nA box plot would be effective here to show the distribution, with the median at 34 and potential outliers at 12.",
            
            "writing": "I notice your paragraph could be improved in these areas:\n\n1. **Sentence Variety**: Your sentences have similar structures. Try mixing short and long sentences.\n2. **Active Voice**: Consider using more active voice to make it more engaging.\n3. **Transition Words**: Add transitions like 'however', 'therefore', or 'in addition' to improve flow.\n\nCould you share the specific text you'd like help with?",
            
            "career": "To provide relevant career advice, I need to know:\n\n1. What industry or field are you in?\n2. What's your current experience level (entry, mid, senior)?\n3. What are your long-term career goals?\n\nOnce you share these details, I can suggest concrete steps for your situation.",
            
            "unclear": "I want to help you, but I need to understand what kind of assistance you're looking for. Please clarify if you need help with:\n• 💻 Coding and programming\n• 📊 Data analysis and statistics\n• ✍️ Writing improvement and editing\n• 💼 Career advice and professional development\n\nCould you provide more details about what you'd like help with?"
        }
    
    def _generate_response(self, system_prompt: str, user_message: str, intent: str) -> str:
        """Generate response using specified system prompt or mock."""
        if self.mock_mode:
            logger.info(f"Using mock response for intent: {intent}")
            return self.mock_responses.get(intent, self.mock_responses["unclear"])
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Response generation failed: {str(e)}")
            return "I'm having trouble generating a response. Please try again."
    
    def _handle_unclear_intent(self, user_message: str) -> str:
        """Handle unclear intent by asking for clarification."""
        return self.mock_responses["unclear"]
    
    def route_and_respond(self, message: str, intent: Dict[str, Any]) -> str:
        """
        Route intent to appropriate expert and generate response.
        
        Args:
            message: Original user message
            intent: Classified intent with confidence
            
        Returns:
            Generated response string
        """
        intent_label = intent.get("intent", "unclear")
        confidence = intent.get("confidence", 0.0)
        
        # Check confidence threshold
        if confidence < self.confidence_threshold:
            logger.info(f"Low confidence ({confidence}) for intent {intent_label}, treating as unclear")
            intent_label = "unclear"
        
        # Handle unclear intent
        if intent_label == "unclear":
            return self._handle_unclear_intent(message)
        
        # Get appropriate system prompt
        system_prompt = self.system_prompts.get(intent_label)
        if not system_prompt:
            logger.warning(f"No system prompt found for intent: {intent_label}")
            return self._handle_unclear_intent(message)
        
        # Generate response using expert persona
        return self._generate_response(system_prompt, message, intent_label)