import google.generativeai as genai
import json
import logging
import re
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class GeminiAdapter:
    """Adapter for Google's Gemini API (completely free tier)."""
    
    # Mock responses for fallback - Using properly formatted strings
    MOCK_RESPONSES = {
        "code": (
            "Here's how to sort a list in Python:\n\n"
            "```python\n"
            "# Using sorted() function (returns new list)\n"
            "original_list = [3, 1, 4, 1, 5, 9, 2]\n"
            "sorted_list = sorted(original_list)\n"
            "print(sorted_list)  # [1, 1, 2, 3, 4, 5, 9]\n\n"
            "# Using sort() method (in-place)\n"
            "my_list = [3, 1, 4, 1, 5]\n"
            "my_list.sort()\n"
            "print(my_list)  # [1, 1, 3, 4, 5]\n\n"
            "# Sorting with custom key\n"
            "students = [('Alice', 22), ('Bob', 19), ('Charlie', 21)]\n"
            "students.sort(key=lambda x: x[1])  # Sort by age\n"
            "print(students)  # [('Bob', 19), ('Charlie', 21), ('Alice', 22)]\n"
            "```\n\n"
            "**Key Points:**\n"
            "- `sorted()` works on any iterable and returns a **new** list\n"
            "- `sort()` modifies the list **in-place** and returns `None`\n"
            "- Use `reverse=True` for descending order: `sorted(list, reverse=True)`\n"
            "- Use `key` parameter for custom sorting logic\n"
            "- For objects, you can sort by attributes: `sorted(objects, key=lambda x: x.attribute)`"
        ),
        
        "data": (
            "📊 **Data Analysis Results**\n\n"
            "Based on the numbers provided, here's the statistical analysis:\n\n"
            "**Dataset**: [12, 45, 23, 67, 34]\n\n"
            "| Metric | Value |\n"
            "|--------|-------|\n"
            "| Mean (Average) | 36.2 |\n"
            "| Median | 34 |\n"
            "| Mode | No mode (all unique) |\n"
            "| Range | 55 (67 - 12) |\n"
            "| Variance | 404.7 |\n"
            "| Standard Deviation | 20.1 |\n\n"
            "📈 **Visualization Suggestions:**\n"
            "- A **box plot** would effectively show the distribution and potential outliers\n"
            "- A **histogram** would display the frequency distribution\n"
            "- A **scatter plot** if this is part of a time series\n\n"
            "💡 **Insights:**\n"
            "- The data is slightly right-skewed (mean > median)\n"
            "- Values are spread across a wide range (12 to 67)\n"
            "- No clear clustering pattern in this small dataset"
        ),
        
        "writing": (
            "✍️ **Writing Coach Feedback**\n\n"
            "I've analyzed your text and here are specific suggestions for improvement:\n\n"
            "**Issues Identified:**\n"
            "1. **Passive Voice**: Try using active voice for stronger, clearer sentences\n"
            "2. **Wordiness**: Some sentences contain filler words that can be removed\n"
            "3. **Structure**: Consider varying sentence length for better flow\n\n"
            "**Before & After Examples:**\n\n"
            "❌ *Before:* \"The meeting was attended by the team members who were present.\"\n"
            "✅ *After:* \"The team attended the meeting.\"\n\n"
            "❌ *Before:* \"It is important to note that the document needs to be reviewed.\"\n"
            "✅ *After:* \"Please review the document.\"\n\n"
            "**Quick Tips:**\n"
            "- Replace \"was/were + verb\" with active verbs\n"
            "- Remove phrases like \"it is important to note that\"\n"
            "- Use transition words between paragraphs\n"
            "- Read your text aloud to catch awkward phrasing\n\n"
            "Would you like me to review a specific paragraph or provide more targeted feedback?"
        ),
        
        "career": (
            "💼 **Career Advisor**\n\n"
            "To provide you with the most relevant career advice, I need to understand your situation better:\n\n"
            "**Please share:**\n"
            "1. **Current Role**: What's your current position or field?\n"
            "2. **Experience Level**: Entry-level, mid-career, or senior?\n"
            "3. **Goals**: What are you trying to achieve? (promotion, career change, skill development)\n"
            "4. **Industry**: Which industry are you in or targeting?\n\n"
            "**General Tips Based on Common Scenarios:**\n\n"
            "🎯 **For Job Interviews:**\n"
            "- Research the company thoroughly\n"
            "- Prepare STAR method stories (Situation, Task, Action, Result)\n"
            "- Prepare thoughtful questions for the interviewer\n\n"
            "📝 **For Resume Improvement:**\n"
            "- Quantify achievements with numbers\n"
            "- Use action verbs (led, developed, implemented)\n"
            "- Tailor your resume to each job description\n\n"
            "🚀 **For Career Growth:**\n"
            "- Identify skills gaps in your target role\n"
            "- Find mentors in your industry\n"
            "- Build your professional network\n\n"
            "What specific area would you like to focus on?"
        ),
        
        "unclear": (
            "🤔 I want to help you, but I need to understand what kind of assistance you're looking for.\n\n"
            "**Please clarify if you need help with:**\n\n"
            "💻 **Coding & Programming**\n"
            "- Debugging code\n"
            "- Algorithm explanations\n"
            "- Best practices\n"
            "- Language-specific questions\n\n"
            "📊 **Data Analysis**\n"
            "- Statistical analysis\n"
            "- Data visualization\n"
            "- Number crunching\n"
            "- Pattern recognition\n\n"
            "✍️ **Writing Improvement**\n"
            "- Grammar and style\n"
            "- Structure and flow\n"
            "- Professional writing\n"
            "- Creative writing\n\n"
            "💼 **Career Advice**\n"
            "- Job interviews\n"
            "- Resume review\n"
            "- Career planning\n"
            "- Professional development\n\n"
            "**Could you provide more details about what you'd like help with?**"
        )
    }
    
    def __init__(self, api_key: str, model: str = "gemini-2.0-flash"):
        """
        Initialize Gemini adapter.
        
        Args:
            api_key: Google AI Studio API key
            model: Gemini model to use (gemini-2.0-flash, gemini-2.5-pro, etc.)
        """
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)
        self.model_name = model
        logger.info(f"✅ Gemini adapter initialized with model: {model}")
    
    def classify_intent(self, message: str) -> Dict[str, Any]:
        """
        Classify user intent using Gemini.
        
        Args:
            message: User input message
            
        Returns:
            Dictionary with 'intent' and 'confidence' keys
        """
        prompt = f"""You are an intent classifier for a prompt routing system. 
Your task is to classify the user's intent into EXACTLY ONE of these categories:
- code: Programming, debugging, technical questions
- data: Data analysis, statistics, numbers, datasets
- writing: Writing improvement, editing, grammar
- career: Career advice, jobs, interviews, professional development
- unclear: The intent is ambiguous or doesn't fit other categories

Return ONLY a valid JSON object with two keys:
1. 'intent': string (must be exactly one of: code, data, writing, career, unclear)
2. 'confidence': float between 0.0 and 1.0 representing your certainty

Examples:
- "how do I sort a list in python?" -> {{"intent": "code", "confidence": 0.95}}
- "what's the average of 10,20,30?" -> {{"intent": "data", "confidence": 0.9}}
- "help me improve this paragraph" -> {{"intent": "writing", "confidence": 0.85}}
- "how to prepare for interview?" -> {{"intent": "career", "confidence": 0.92}}
- "hello" -> {{"intent": "unclear", "confidence": 0.4}}

User message: {message}

JSON response:"""
        
        try:
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Clean the response (remove markdown code blocks if present)
            response_text = self._clean_json_response(response_text)
            
            # Parse JSON
            result = json.loads(response_text)
            
            # Validate structure
            if not self._validate_intent_result(result):
                logger.warning(f"Invalid intent result structure: {result}")
                return {"intent": "unclear", "confidence": 0.0}
            
            # Validate intent is allowed
            allowed_intents = ["code", "data", "writing", "career", "unclear"]
            if result["intent"] not in allowed_intents:
                logger.warning(f"Invalid intent value: {result['intent']}")
                return {"intent": "unclear", "confidence": 0.0}
            
            # Ensure confidence is float
            result["confidence"] = float(result["confidence"])
            
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            # Fallback to keyword-based classification
            return self._keyword_fallback_classify(message)
        except Exception as e:
            logger.error(f"Gemini classification error: {e}")
            return self._keyword_fallback_classify(message)
    
    def generate_response(self, system_prompt: str, user_message: str, intent: str) -> str:
        """
        Generate response using Gemini.
        
        Args:
            system_prompt: Expert system prompt
            user_message: Original user message
            intent: Classified intent
            
        Returns:
            Generated response
        """
        full_prompt = f"""{system_prompt}

User query: {user_message}

Provide your response as the expert described above. Be helpful, concise, and specific to the user's needs."""
        
        try:
            response = self.model.generate_content(full_prompt)
            return response.text
        except Exception as e:
            logger.error(f"Gemini generation error: {e}")
            # Fallback to mock response
            return self.MOCK_RESPONSES.get(intent, self.MOCK_RESPONSES["unclear"])
    
    def _clean_json_response(self, text: str) -> str:
        """Clean JSON response from markdown formatting."""
        # Remove markdown code blocks
        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "").strip()
        elif text.startswith("```"):
            text = text.replace("```", "").strip()
        
        # Find JSON object if there's extra text
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            text = json_match.group()
        
        return text.strip()
    
    def _validate_intent_result(self, result: Dict) -> bool:
        """Validate intent classification result."""
        if not isinstance(result, dict):
            return False
        if "intent" not in result or "confidence" not in result:
            return False
        if not isinstance(result["intent"], str):
            return False
        if not isinstance(result["confidence"], (int, float)):
            return False
        return True
    
    def _keyword_fallback_classify(self, message: str) -> Dict[str, Any]:
        """Fallback classification using keywords."""
        message_lower = message.lower()
        
        # Code keywords
        code_keywords = ['python', 'java', 'javascript', 'code', 'function', 
                        'bug', 'debug', 'sort', 'list', 'array', 'programming',
                        'algorithm', 'variable', 'loop', 'class', 'method']
        
        # Data keywords
        data_keywords = ['data', 'average', 'mean', 'median', 'statistics',
                        'numbers', 'chart', 'graph', 'pivot', 'table', 'dataset',
                        'correlation', 'distribution', 'analysis']
        
        # Writing keywords
        writing_keywords = ['write', 'paragraph', 'essay', 'grammar', 'sentence',
                           'edit', 'rewrite', 'proofread', 'verbose', 'passive',
                           'style', 'clarity', 'structure']
        
        # Career keywords
        career_keywords = ['career', 'job', 'interview', 'resume', 'cv',
                          'promotion', 'salary', 'profession', 'work',
                          'employer', 'hire', 'cover letter']
        
        # Count matches
        code_score = sum(1 for kw in code_keywords if kw in message_lower)
        data_score = sum(1 for kw in data_keywords if kw in message_lower)
        writing_score = sum(1 for kw in writing_keywords if kw in message_lower)
        career_score = sum(1 for kw in career_keywords if kw in message_lower)
        
        scores = {
            "code": code_score,
            "data": data_score,
            "writing": writing_score,
            "career": career_score
        }
        
        max_intent = max(scores, key=scores.get)
        max_score = scores[max_intent]
        
        if max_score == 0:
            return {"intent": "unclear", "confidence": 0.3}
        
        # Calculate confidence based on score
        confidence = min(0.5 + (max_score * 0.1), 0.95)
        
        return {"intent": max_intent, "confidence": confidence}