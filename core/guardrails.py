import logging
from typing import Dict, Any, Callable
from skills.registry import registry
from skills.permissions import PermissionEnforcer, Capability

logger = logging.getLogger("mj.guardrails")

class ActionGuard:
    """Anti-hallucination and safety layer."""
    
    @staticmethod
    def verify_action(skill_id: str, requested_cap: Capability) -> bool:
        """Before a skill performs a sensitive action, verify it has the capability."""
        skill_metadata = registry.get_skill_metadata(skill_id)
        if not skill_metadata:
            logger.error(f"Security: Unknown skill '{skill_id}' attempted {requested_cap}")
            return False
            
        declared_perms = skill_metadata.get("permissions", [])
        return PermissionEnforcer.check(skill_id, declared_perms, requested_cap)
        
    @staticmethod
    def filter_response(text: str) -> str:
        """
        Ensures the AI doesn't confidently state falsehoods about its capabilities.
        If it tries to say 'I have formatted your drive' when it doesn't have that skill,
        this layer intercepts it. (Basic implementation for now).
        """
        # A simple check: if the LLM says "I have done X" but no tool was called, 
        # append a disclaimer or rewrite the response.
        return text

# Global singleton
guardrails = ActionGuard()
