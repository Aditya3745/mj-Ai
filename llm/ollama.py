import logging
import httpx
from typing import List, Dict, Optional

from core.config import OLLAMA_HOST, OLLAMA_MODEL
from llm.persona import persona

logger = logging.getLogger("mj.llm")

class OllamaEngine:
    """Handles communication with the local Ollama LLM server."""
    
    def __init__(self):
        self.host = OLLAMA_HOST
        self.model = OLLAMA_MODEL
        self.generate_url = f"{self.host}/api/generate"
        self.chat_url = f"{self.host}/api/chat"
        
    async def chat(self, messages: List[Dict[str, str]], context_data: dict = None) -> str:
        """
        Send a chat completion request to Ollama.
        Automatically injects the MJ Hinglish Persona.
        """
        # Prepare system prompt with context if available
        system_content = persona.SYSTEM_INSTRUCTION
        if context_data:
            system_content += f"\n\nCURRENT CONTEXT:\n{context_data}"
            
        # Ensure system prompt is first
        if not messages or messages[0].get("role") != "system":
            messages.insert(0, {"role": "system", "content": system_content})
            
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.6,
                "num_ctx": 4096
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(self.chat_url, json=payload)
                response.raise_for_status()
                
                data = response.json()
                raw_reply = data.get("message", {}).get("content", "")
                
                # Apply post-processing filter
                filtered_reply = persona.filter_formal_hindi(raw_reply)
                return filtered_reply
                
        except httpx.ConnectError:
            logger.error("Ollama is not running or reachable.")
            return "Ollama engine abhi down hai. Background mein start ho raha hai, ek minute ruko."
        except Exception as e:
            logger.error(f"Ollama API Error: {e}", exc_info=True)
            return "Mujhe samajh nahi aaya, dimag thoda ghoom gaya mera."
            
    async def generate_json(self, prompt: str) -> str:
        """Forces JSON output from Ollama (useful for Data Extraction & Validation)."""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "format": "json",
            "stream": False,
            "options": {
                "temperature": 0.2
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(self.generate_url, json=payload)
                response.raise_for_status()
                return response.json().get("response", "{}")
        except Exception as e:
            logger.error(f"Ollama JSON Error: {e}")
            return "{}"

# Global singleton
llm_engine = OllamaEngine()
