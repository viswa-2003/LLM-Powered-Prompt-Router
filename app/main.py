import os
import logging
from dotenv import load_dotenv
from typing import Optional

from .classifier import IntentClassifier
from .router import PromptRouter
from .logger import RouteLogger
from .utils import detect_manual_override
from .gemini_adapter import GeminiAdapter

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class PromptRouterService:
    """Main service orchestrating intent classification and routing."""
    
    def __init__(self):
        # Check which LLM provider to use
        use_gemini = os.getenv("USE_GEMINI", "true").lower() == "true"  # Default to Gemini
        use_openai = os.getenv("USE_OPENAI", "false").lower() == "true"
        mock_mode = os.getenv("MOCK_MODE", "false").lower() == "true"
        
        self.use_gemini = use_gemini and not mock_mode
        self.use_openai = use_openai and not mock_mode and not self.use_gemini
        self.mock_mode = mock_mode
        
        logger.info(f"Configuration: USE_GEMINI={use_gemini}, USE_OPENAI={use_openai}, MOCK_MODE={mock_mode}")
        
        # Initialize the appropriate adapter
        if self.use_gemini:
            # Use FREE Gemini API
            gemini_key = os.getenv("GEMINI_API_KEY")
            gemini_model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
            
            if gemini_key and gemini_key != "your_new_generated_key_here":
                self.gemini = GeminiAdapter(
                    api_key=gemini_key,
                    model=gemini_model
                )
                logger.info(f"🚀 Using FREE Gemini API with model: {gemini_model}")
                # We don't need classifier/router when using Gemini
                self.classifier = None
                self.router = None
            else:
                logger.warning("GEMINI_API_KEY not found or invalid, falling back to mock mode")
                self.mock_mode = True
                self.use_gemini = False
                
        elif self.use_openai:
            # Use OpenAI (requires payment)
            try:
                self.classifier = IntentClassifier(
                    api_key=os.getenv("OPENAI_API_KEY"),
                    model=os.getenv("CLASSIFIER_MODEL", "gpt-3.5-turbo"),
                    temperature=float(os.getenv("CLASSIFIER_TEMPERATURE", 0.3)),
                    max_tokens=int(os.getenv("CLASSIFIER_MAX_TOKENS", 150)),
                    mock_mode=False
                )
                
                self.router = PromptRouter(
                    api_key=os.getenv("OPENAI_API_KEY"),
                    model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
                    temperature=float(os.getenv("OPENAI_TEMPERATURE", 0.7)),
                    max_tokens=int(os.getenv("OPENAI_MAX_TOKENS", 500)),
                    confidence_threshold=float(os.getenv("CONFIDENCE_THRESHOLD", 0.7)),
                    mock_mode=False
                )
                self.gemini = None
                logger.info("⚠️ Using OpenAI API (payment may be required)")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI: {e}")
                self.mock_mode = True
                self.use_openai = False
        
        # Initialize mock components if needed
        if self.mock_mode or (not self.use_gemini and not self.use_openai):
            logger.info("🔧 Initializing MOCK MODE components")
            self.classifier = IntentClassifier(
                api_key="dummy_key",
                mock_mode=True
            )
            self.router = PromptRouter(
                api_key="dummy_key",
                mock_mode=True
            )
            self.gemini = None
            logger.info("🔧 Running in MOCK MODE - no actual API calls")
        
        self.logger = RouteLogger(os.getenv("LOG_FILE", "route_log.jsonl"))
    
    def process_message(self, message: str) -> str:
        """
        Process a single user message through the complete pipeline.
        
        Args:
            message: User input message
            
        Returns:
            Final response string
        """
        try:
            # Check for manual override
            override_intent, cleaned_message = detect_manual_override(message)
            
            if override_intent:
                logger.info(f"Manual override detected: {override_intent}")
                intent = {"intent": override_intent, "confidence": 1.0}
            else:
                # Classify intent based on selected provider
                logger.info(f"Classifying intent for message: {message[:50]}...")
                
                if self.use_gemini and self.gemini:
                    intent = self.gemini.classify_intent(cleaned_message)
                elif self.classifier:
                    intent = self.classifier.classify_intent(cleaned_message)
                else:
                    # Fallback to mock
                    logger.warning("No classifier available, using mock")
                    from .classifier import IntentClassifier
                    mock_classifier = IntentClassifier(api_key="dummy", mock_mode=True)
                    intent = mock_classifier.classify_intent(cleaned_message)
            
            logger.info(f"Classified intent: {intent}")
            
            # Generate response based on selected provider
            if self.use_gemini and self.gemini:
                from .prompts import SYSTEM_PROMPTS
                system_prompt = SYSTEM_PROMPTS.get(
                    intent["intent"], 
                    SYSTEM_PROMPTS["unclear"]
                )
                response = self.gemini.generate_response(
                    system_prompt=system_prompt,
                    user_message=cleaned_message,
                    intent=intent["intent"]
                )
            elif self.router:
                response = self.router.route_and_respond(cleaned_message, intent)
            else:
                # Fallback to mock
                logger.warning("No router available, using mock")
                from .router import PromptRouter
                mock_router = PromptRouter(api_key="dummy", mock_mode=True)
                response = mock_router.route_and_respond(cleaned_message, intent)
            
            # Log the interaction
            provider = "gemini" if self.use_gemini else "openai" if self.use_openai else "mock"
            self.logger.log_entry(
                intent=intent["intent"],
                confidence=intent["confidence"],
                user_message=message,
                final_response=response,
                metadata={
                    "manual_override": bool(override_intent),
                    "provider": provider
                }
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}")
            error_response = "I encountered an error processing your request. Please try again."
            
            # Log error
            self.logger.log_entry(
                intent="error",
                confidence=0.0,
                user_message=message,
                final_response=error_response,
                metadata={"error": str(e)}
            )
            
            return error_response

def main():
    """Command-line interface for testing."""
    service = PromptRouterService()
    
    print("\n" + "="*60)
    print("🤖 LLM-Powered Prompt Router")
    print("="*60)
    
    # Show current mode
    if service.use_gemini:
        print("✨ Using FREE Google Gemini API - No payment needed!")
    elif service.use_openai:
        print("⚠️ Using OpenAI API (payment may be required)")
    elif service.mock_mode:
        print("🔧 Running in MOCK MODE")
    
    print("\nCommands:")
    print("  @code     - Force code expert mode")
    print("  @data     - Force data analyst mode")
    print("  @writing  - Force writing coach mode")
    print("  @career   - Force career advisor mode")
    print("  quit      - Exit the program")
    print("\n" + "="*60)
    
    while True:
        try:
            user_input = input("\n👤 You: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye!")
                break
            
            if not user_input:
                continue
            
            print("\n🤖 Assistant: ", end="", flush=True)
            response = service.process_message(user_input)
            print(response)
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")

if __name__ == "__main__":
    main()