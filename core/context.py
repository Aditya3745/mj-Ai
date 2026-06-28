import collections
import asyncio
from typing import Dict, Any, Callable, List
import logging

logger = logging.getLogger("mj.context")

class ActionRecord:
    def __init__(self, action_id: str, params: dict, reversal_func: Callable):
        self.action_id = action_id
        self.params = params
        self.reversal_func = reversal_func

class SessionContext:
    """Manages short-term memory, conversation history, and undo stack."""
    
    def __init__(self, max_history=20):
        # Conversation history for LLM
        self.chat_history: List[Dict[str, str]] = []
        self.max_history = max_history
        
        # Undo stack
        self.action_history = collections.deque(maxlen=10)
        
    def add_message(self, role: str, content: str):
        """Add a message to short-term memory."""
        self.chat_history.append({"role": role, "content": content})
        if len(self.chat_history) > self.max_history:
            self.chat_history.pop(0)
            
    def get_llm_context(self) -> List[Dict[str, str]]:
        """Returns the recent conversation history for Ollama."""
        return list(self.chat_history)
        
    def record_action(self, action_id: str, params: dict, reversal_func: Callable):
        """Record an action that can be undone."""
        self.action_history.append(ActionRecord(action_id, params, reversal_func))
        
    async def undo_last_action(self) -> str:
        """Undo the most recent reversible action."""
        if not self.action_history:
            return "Koi action undo karne ke liye nahi hai."
            
        last_action = self.action_history.pop()
        try:
            # Reversal funcs might be async or sync
            if hasattr(last_action.reversal_func, "__await__") or asyncio.iscoroutinefunction(last_action.reversal_func):
                result = await last_action.reversal_func(last_action.params)
            else:
                result = last_action.reversal_func(last_action.params)
            
            logger.info(f"Undid action: {last_action.action_id}")
            return f"Theek hai, main {last_action.action_id} undo kar diya."
        except Exception as e:
            logger.error(f"Failed to undo {last_action.action_id}: {e}", exc_info=True)
            return "Undo karne mein koi error aa gaya."

# Global singleton
session = SessionContext()
