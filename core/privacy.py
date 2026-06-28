import re

class PrivacyFilter:
    """Masks Personally Identifiable Information (PII) before logging or sending to LLM."""
    
    def __init__(self):
        self.patterns = [
            # Credit Cards (basic 16 digit combinations)
            (r'\b(?:\d{4}[ -]?){3}\d{4}\b', "[CREDIT_CARD_REDACTED]"),
            # Emails
            (r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b', "[EMAIL_REDACTED]"),
            # Indian Phone Numbers (+91 or 10 digits)
            (r'\b(?:\+91[-.\s]?)?[789]\d{9}\b', "[PHONE_REDACTED]"),
            # Passwords (if user explicitly says "my password is ...")
            (r'(?i)(password\s+(is|:|eq|equals)\s+)(\S+)', r'\1[PASSWORD_REDACTED]')
        ]
        self.compiled_patterns = [(re.compile(p), r) for p, r in self.patterns]
        
    def redact(self, text: str) -> str:
        """Replace sensitive information with redaction tags."""
        if not text:
            return text
            
        redacted = text
        for pattern, replacement in self.compiled_patterns:
            redacted = pattern.sub(replacement, redacted)
            
        return redacted

# Global singleton
privacy_filter = PrivacyFilter()
