import os
from dotenv import load_dotenv

load_dotenv()

print("Testing imports...")

try:
    import google.generativeai as genai
    print("✅ google.generativeai imported successfully")
except ImportError as e:
    print(f"❌ Failed to import google.generativeai: {e}")
    print("Run: pip install google-generativeai")

try:
    from app.gemini_adapter import GeminiAdapter
    print("✅ GeminiAdapter imported successfully")
except ImportError as e:
    print(f"❌ Failed to import GeminiAdapter: {e}")

print(f"\nGEMINI_API_KEY: {os.getenv('GEMINI_API_KEY', 'Not found')[:10]}...")