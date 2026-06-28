import logging
import pyttsx3
from core.config import VOICE_ENABLED, TTS_ENGINE

logger = logging.getLogger("mj.speaker")

class OfflineSpeaker:
    """Handles Text-To-Speech (TTS) for MJ."""
    
    def __init__(self):
        self.enabled = VOICE_ENABLED
        self.engine = None
        if self.enabled and TTS_ENGINE == "pyttsx3":
            try:
                self.engine = pyttsx3.init()
                self._setup_voice()
            except Exception as e:
                logger.error(f"Failed to init pyttsx3: {e}")
                self.enabled = False

    def _setup_voice(self):
        """Tries to find a female voice (preferably Hindi/English)."""
        if not self.engine:
            return
            
        voices = self.engine.getProperty('voices')
        # Simple heuristic to find a female voice
        for voice in voices:
            if "Zira" in voice.name or "female" in voice.name.lower() or "kalpana" in voice.name.lower():
                self.engine.setProperty('voice', voice.id)
                break
                
        # Set a slightly faster, energetic rate
        self.engine.setProperty('rate', 170)

    def speak(self, text: str):
        """Speaks the text synchronously."""
        if not self.enabled or not self.engine or not text:
            return
            
        try:
            logger.info(f"Speaking: {text}")
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            logger.error(f"TTS Error: {e}")

# Global singleton
speaker = OfflineSpeaker()
