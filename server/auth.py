import secrets
import logging
from pathlib import Path
from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader

from core.config import MJ_API_KEY, BASE_DIR

logger = logging.getLogger("mj.auth")

API_KEY_NAME = "Authorization"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

class APISecurity:
    """Secures the local web server against unauthorized network access."""
    
    def __init__(self):
        self.api_key = MJ_API_KEY
        if not self.api_key:
            self._generate_and_save_key()
            
    def _generate_and_save_key(self):
        """Generates a secure random API key on first boot."""
        self.api_key = f"mj_{secrets.token_urlsafe(32)}"
        
        env_path = BASE_DIR / ".env"
        # If .env doesn't exist, it creates it. If it does, appends or replaces.
        lines = []
        if env_path.exists():
            with open(env_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
                
        # Remove old key if exists
        lines = [line for line in lines if not line.startswith("MJ_API_KEY=")]
        lines.append(f"\nMJ_API_KEY={self.api_key}\n")
        
        with open(env_path, "w", encoding="utf-8") as f:
            f.writelines(lines)
            
        logger.info(f"Generated new MJ_API_KEY and saved to .env")
        print(f"\n[SECURITY] A new API Key was generated: {self.api_key}")
        print("Save this key. You will need it to connect the Web UI or Mobile App.\n")
        
    async def verify_key(self, api_key_header: str = Security(api_key_header)):
        """FastAPI dependency to verify the API key."""
        if not api_key_header:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing API Key",
            )
            
        # Strip "Bearer " if provided
        key = api_key_header.replace("Bearer ", "").strip()
        
        if key != self.api_key:
            logger.warning("Failed authentication attempt.")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid API Key",
            )
        return key

# Global singleton
security = APISecurity()
