import logging
import json
from pathlib import Path
from rag.engine import search_engine
from core.config import DATA_DIR

logger = logging.getLogger("mj.offline_kb")

class OfflineKnowledgeBase:
    """Manages offline facts to seed the RAG engine."""
    
    def __init__(self):
        self.facts_file = DATA_DIR / "facts.json"
        self._ensure_file_exists()
        
    def _ensure_file_exists(self):
        if not self.facts_file.exists():
            default_facts = [
                "MJ ek personal AI assistant hai jo offline kaam karti hai.",
                "MJ ko Aditya ne banaya hai.",
                "MJ zero-trust security pe chalti hai, aur PII redact karti hai.",
                "20-20-20 rule ka matlab hai: Har 20 minute, 20 feet door dekho, 20 second ke liye. Yeh aankhon ke liye accha hai."
            ]
            with open(self.facts_file, "w", encoding="utf-8") as f:
                json.dump(default_facts, f, indent=4)
                
    def load_facts(self):
        """Loads facts from file into the TF-IDF engine."""
        try:
            with open(self.facts_file, "r", encoding="utf-8") as f:
                facts = json.load(f)
                
            for fact in facts:
                search_engine.add_document(fact)
                
            logger.info(f"Loaded {len(facts)} facts into offline knowledge base.")
        except Exception as e:
            logger.error(f"Failed to load facts: {e}")
            
    def add_fact(self, fact: str):
        """Add a new fact to the KB permanently."""
        try:
            with open(self.facts_file, "r", encoding="utf-8") as f:
                facts = json.load(f)
                
            facts.append(fact)
            
            with open(self.facts_file, "w", encoding="utf-8") as f:
                json.dump(facts, f, indent=4)
                
            search_engine.add_document(fact)
            logger.info("New fact added successfully.")
        except Exception as e:
            logger.error(f"Error adding fact: {e}")

# Global singleton
kb = OfflineKnowledgeBase()
