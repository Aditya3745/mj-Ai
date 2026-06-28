import re

class ParseResult:
    def __init__(self, original_text: str, normalized_text: str):
        self.original_text = original_text
        self.normalized_text = normalized_text

class IntentParser:
    """Natural Language Understanding parser for MJ."""
    
    def __init__(self):
        # Stop words that don't add semantic value to commands
        self.stop_words = ["please", "mj", "hey", "can", "you", "kripya", "zara", "bhai", "yaar"]
        
    def parse(self, text: str) -> ParseResult:
        """Normalizes input text for better pattern matching."""
        normalized = text.lower().strip()
        
        # Remove punctuation
        normalized = re.sub(r'[^\w\s]', '', normalized)
        
        # Standardize Hinglish shorthands
        shorthand_map = {
            "ky": "kya", "h": "hai", "rha": "raha", "rhe": "rahe", 
            "khol": "kholo", "bt": "batao", "kr": "kar", "bta": "batao"
        }
        
        # Remove stop words and map shorthands
        words = normalized.split()
        filtered_words = []
        for w in words:
            if w not in self.stop_words:
                filtered_words.append(shorthand_map.get(w, w))
        
        # If everything was a stop word (e.g. "mj please"), fallback to original
        if not filtered_words:
            normalized = text.lower().strip()
        else:
            normalized = " ".join(filtered_words)
            
        return ParseResult(
            original_text=text,
            normalized_text=normalized
        )

# Global singleton
parser = IntentParser()
