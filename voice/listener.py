import logging
import asyncio
import sounddevice as sd
import numpy as np
from faster_whisper import WhisperModel
from core.config import VOICE_ENABLED, WAKE_WORD, STT_MODEL_SIZE

logger = logging.getLogger("mj.listener")

class OfflineListener:
    """Handles offline Speech-to-Text (STT) and Wake Word detection using Faster-Whisper."""
    
    def __init__(self):
        self.enabled = VOICE_ENABLED
        self.model = None
        self.is_listening = False
        
        if self.enabled:
            # We load model asynchronously or in a thread to not block main thread
            self._load_model()
            
    def _load_model(self):
        try:
            logger.info(f"Loading faster-whisper model ({STT_MODEL_SIZE})...")
            # compute_type="int8" to save RAM (8GB constraint)
            self.model = WhisperModel(STT_MODEL_SIZE, device="cpu", compute_type="int8")
            logger.info("Whisper model loaded.")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            self.enabled = False
            
    async def listen_for_wake_word(self):
        """Placeholder for continuous audio stream listening."""
        if not self.enabled or not self.model:
            return False
            
        # For now, we simulate a blocking wait or basic threshold check.
        # In a real environment, this uses VAD + sliding window over sd.InputStream.
        await asyncio.sleep(0.1)
        return False
        
    async def listen_for_command(self) -> str:
        """Records a command and transcribes it using Whisper."""
        if not self.enabled or not self.model:
            return ""
            
        try:
            logger.info("Listening for command (5 seconds)...")
            sample_rate = 16000
            duration = 5  # Record for 5 seconds as a basic implementation
            
            # Record audio synchronously (or in executor)
            recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='float32')
            sd.wait()
            
            logger.info("Recording finished. Transcribing...")
            audio_data = np.squeeze(recording)
            
            # Run inference
            segments, info = self.model.transcribe(audio_data, beam_size=5)
            transcript = " ".join([segment.text for segment in segments])
            
            logger.info(f"Transcript: {transcript}")
            return transcript.strip()
        except Exception as e:
            logger.error(f"Error during audio recording/transcription: {e}")
            return ""

    def transcribe_file(self, filepath: str) -> str:
        """Transcribes an audio file directly."""
        if not self.enabled or not self.model:
            return ""
        try:
            segments, info = self.model.transcribe(filepath, beam_size=5)
            transcript = " ".join([segment.text for segment in segments])
            return transcript.strip()
        except Exception as e:
            logger.error(f"Error during file transcription: {e}")
            return ""

# Global singleton
listener = OfflineListener()
