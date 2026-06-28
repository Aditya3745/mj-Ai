import re
import logging

logger = logging.getLogger("mj.empathy")

class EmpathyEngine:
    """Detects user mood and adapts MJ's behavior to be caring and supportive."""
    
    def __init__(self):
        self.mood_indicators = {
            "tired": [r"\bthak gaya\b", r"\btired\b", r"\bneend\b", r"\baaram karna\b"],
            "stressed": [r"\bdimag kharab\b", r"\bstressed\b", r"\bheadache\b", r"\bsir dard\b", r"\bpareshan\b"],
            "sad": [r"\bsad\b", r"\budas\b", r"\bakela\b", r"\baccha nahi lag raha\b"],
            "sick": [r"\bbimar\b", r"\bfever\b", r"\bkhasi\b", r"\bill\b", r"\bpain\b"]
        }
        
        self.mood_responses = {
            "tired": "Tum thak gaye lag rahe ho. Thoda aaram kar lo.",
            "stressed": "Koi nahi, take a deep breath. Main lofi music chala doon?",
            "sad": "Kya hua? Sab theek? Main kuch accha joke sunau?",
            "sick": "Dhyan rakho apna. Dawai khayi? Paani pite rehna."
        }
        
    def analyze_mood(self, text: str) -> str:
        """Detect emotional state from text."""
        text = text.lower()
        for mood, patterns in self.mood_indicators.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    return mood
        return "neutral"
        
    def adjust_response(self, text: str, base_response: str) -> str:
        """Inject warmth based on mood."""
        mood = self.analyze_mood(text)
        if mood == "neutral":
            return base_response
            
        caring_prefix = self.mood_responses[mood]
        return f"{caring_prefix} {base_response}"

# Global singleton
empathy = EmpathyEngine()
