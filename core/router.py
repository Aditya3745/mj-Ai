import logging
from core.intent import parser
from skills.registry import registry
from llm.ollama import llm_engine
from core.memory import memory
from core.privacy import privacy_filter
from rag.engine import search_engine
from scraper.engine import scraper

logger = logging.getLogger("mj.router")

class RequestRouter:
    """Routes user queries through the 3-layer architecture: Skills -> Scraper -> LLM."""
    
    async def route(self, raw_text: str, context_history: str = None) -> dict:
        """
        Main entry point for a user command.
        Returns a dict with success status, response text, and metadata.
        """
        if not raw_text or not raw_text.strip():
            return {"success": False, "response": "Kuch sunai nahi diya.", "source": "none"}
            
        # 1. Parse and normalize
        parsed = parser.parse(raw_text)
        logger.info(f"Routing query: '{parsed.original_text}' (Normalized: '{parsed.normalized_text}')")
        
        # 2. Layer 1: Skill Registry (Fast Offline Match)
        func, match, skill_id = registry.find_skill(parsed.normalized_text)
        if func:
            logger.info(f"Matched skill: {skill_id}")
            try:
                # Execute skill
                response = func(match)
                return {
                    "success": True,
                    "response": response,
                    "source": f"skill:{skill_id}"
                }
            except Exception as e:
                logger.error(f"Error in skill {skill_id}: {e}", exc_info=True)
                return {
                    "success": False,
                    "response": f"Yeh karne mein error aa gaya: {str(e)}",
                    "source": f"skill:{skill_id}"
                }
                
        # 3. Layer 2: Web Scraper Engine (Live Data)
        # TODO: Integrate scraper.engine
        
        # 4. Layer 3: RAG + Ollama (Fallback Thinking)
        logger.info("No skill matched, falling back to LLM.")
        
        # Redact PII before sending to LLM
        safe_text = privacy_filter.redact(parsed.normalized_text)
        
        # Retrieval from offline KB
        search_results = search_engine.search(safe_text, top_k=2)
        context_data = ""
        if search_results:
            context_data += "Here is some known information:\n" + "\n".join([r[0] for r in search_results]) + "\n"
            logger.info(f"RAG retrieved context: {search_results}")
        else:
            # Fallback to Live Web Scraper
            live_data = await scraper.fetch(safe_text)
            if live_data:
                context_data += "Here is live data from the web:\n" + live_data + "\n"
                logger.info("Scraper retrieved live context.")
                
        context_history = context_history or []
        
        # Phase 3: Fetch relevant long-term memories
        memories = memory.retrieve_relevant_facts(safe_text)
        memory_context = ""
        if memories:
            memory_context = "KNOWN FACTS ABOUT USER:\n" + "\n".join([f"- {m}" for m in memories]) + "\n\n"
            
        messages = context_history + [{"role": "user", "content": memory_context + safe_text}]
        
        # Layer 3: LLM Fallback (Ollama)
        logger.info(f"Router -> Layer 3 (LLM) for: '{safe_text}'")
        
        llm_response = await llm_engine.chat(messages, context_data=context_data)
        return {
            "success": True,
            "response": llm_response,
            "source": "llm"
        }

# Global singleton
router = RequestRouter()
