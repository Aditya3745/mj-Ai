import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- Project Paths ---
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PLUGINS_DIR = BASE_DIR / "plugins"
SKILLS_DIR = BASE_DIR / "skills"
GENERATED_SKILLS_DIR = SKILLS_DIR / "generated"
CRASH_REPORTS_DIR = DATA_DIR / "crash_reports"
BACKUPS_DIR = DATA_DIR / "backups"

# Ensure data directories exist
for directory in [DATA_DIR, PLUGINS_DIR, GENERATED_SKILLS_DIR, CRASH_REPORTS_DIR, BACKUPS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# --- Databases ---
DB_MAIN = DATA_DIR / "mj.db"
DB_RAG = DATA_DIR / "rag_index.db"
DB_SCRAPE = DATA_DIR / "scrape_cache.db"
DB_EVOLUTION = DATA_DIR / "evolution.db"
DB_KNOWLEDGE = DATA_DIR / "knowledge.db"
VAULT_FILE = DATA_DIR / "vault.enc"

# --- LLM Settings (Ollama) ---
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

# --- Voice Settings ---
VOICE_ENABLED = os.getenv("VOICE_ENABLED", "True").lower() == "true"
WAKE_WORD = os.getenv("WAKE_WORD", "hey mj")
TTS_ENGINE = os.getenv("TTS_ENGINE", "pyttsx3") # pyttsx3 or edge-tts
STT_MODEL_SIZE = os.getenv("STT_MODEL_SIZE", "base")

# --- Web UI & API Settings ---
API_PORT = int(os.getenv("API_PORT", 8000))
API_HOST = os.getenv("API_HOST", "0.0.0.0")
MJ_API_KEY = os.getenv("MJ_API_KEY", "") # Should be auto-generated on first boot if empty

# --- Security ---
# Comma-separated list of allowed IPs for the API
ALLOWED_IPS = os.getenv("ALLOWED_IPS", "127.0.0.1,::1").split(",")

# --- Evolution ---
EVOLUTION_AUTO_RUN = os.getenv("EVOLUTION_AUTO_RUN", "True").lower() == "true"
