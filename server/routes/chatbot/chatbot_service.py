from google import genai
from google.genai import types
import json
from datetime import datetime
from typing import List, Dict
from .prompts import MENTAL_HEALTH_SYSTEM_PROMPT, CONVERSATION_STARTERS


class MindMentorGeminiChatbot:

    def __init__(self, api_key: str, model: str = "gemini-3.5-flash-lite"):
        """
        Initialize MindMentor Gemini chatbot
        """
        # Default v1beta client (required for newer Gemini models)
        self.client = genai.Client(api_key=api_key)
        self.model_name = model
        self.max_context_length = 15

        print(f"🤖 Gemini chatbot initialized with model: {self.model_name}")

    # -------------------------------
    # MAIN CHAT RESPONSE
    # -------------------------------

    def generate_response(
        self,
        user_message: str,
        conversation_history: List[Dict] = None
    ) -> Dict:

        try:
            contents = self._prepare_history(conversation_history)

            # Current user message
            contents.append(
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=user_message)]
                )
            )

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=MENTAL_HEALTH_SYSTEM_PROMPT,
                    temperature=0.7
                )
            )

            ai_response = response.text if response.text else "I'm here to listen."

            return {
                "success": True,
                "response": ai_response.strip(),
                "timestamp": datetime.now().isoformat(),
                "model": self.model_name
            }

        except Exception as e:
            print(f"❌ Gemini Chatbot error: {str(e)}")

            fallback = (
                "I'm experiencing technical difficulties right now. "
                "Please try again shortly."
            )

            return {
                "success": False,
                "response": fallback,
                "error": str(e),
                "timestamp": datetime.now().isoformat(),
                "model": self.model_name
            }

    # -------------------------------
    # PREPARE CHAT HISTORY
    # -------------------------------

    def _prepare_history(self, conversation_history: List[Dict] = None):
        if not conversation_history:
            return []

        recent = conversation_history[-self.max_context_length:]
        gemini_history = []

        for msg in recent:
            role = "user" if msg.get("role") == "user" else "model"
            text = msg.get("content", "")
            if text:
                gemini_history.append(
                    types.Content(
                        role=role,
                        parts=[types.Part.from_text(text=text)]
                    )
                )

        return gemini_history

    # -------------------------------
    # CONVERSATION STARTERS
    # -------------------------------

    def get_conversation_starters(self) -> List[str]:
        return CONVERSATION_STARTERS

    # -------------------------------
    # KEYWORD BASED MOOD DETECTION
    # -------------------------------

    def analyze_user_mood(self, message: str) -> Dict:
        mood_keywords = {
            "anxious": ["anxious", "anxiety", "worried", "panic", "stressed"],
            "depressed": ["sad", "depressed", "hopeless", "empty", "worthless"],
            "angry": ["angry", "frustrated", "mad", "furious"],
            "happy": ["happy", "good", "great", "excited", "joy"],
            "lonely": ["lonely", "alone", "isolated"],
            "confused": ["confused", "lost", "uncertain"],
            "overwhelmed": ["overwhelmed", "too much", "can't handle"]
        }

        message_lower = message.lower()
        detected_moods = [
            mood for mood, keywords in mood_keywords.items()
            if any(word in message_lower for word in keywords)
        ]

        crisis_phrases = [
            "suicide", "kill myself", "want to die", "end it all",
            "self harm", "hurt myself", "better off dead"
        ]

        crisis_detected = any(phrase in message_lower for phrase in crisis_phrases)

        return {
            "detected_moods": detected_moods,
            "needs_priority_response": crisis_detected,
            "mood_intensity": len(detected_moods)
        }

    # -------------------------------
    # AI MOOD ANALYSIS
    # -------------------------------

    def generate_mood_summary(self, message: str) -> Dict:
        try:
            prompt = f"""
Analyze this message for emotional indicators:

"{message}"

Return ONLY JSON:

{{
"primary_emotion": "",
"intensity": "low/medium/high",
"support_needed": ""
}}
"""
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )

            text = response.text.strip()
            start = text.find("{")
            end = text.rfind("}") + 1

            if start != -1 and end != -1:
                return json.loads(text[start:end])

            return {
                "primary_emotion": "mixed",
                "intensity": "unknown",
                "support_needed": "general emotional support"
            }

        except Exception as e:
            print(f"❌ Mood analysis error: {str(e)}")
            return {
                "primary_emotion": "mixed",
                "intensity": "unknown",
                "support_needed": "general emotional support"
            }