import re
from typing import List, Dict, Any
import logging
from dataclasses import dataclass

logger = logging.getLogger("mj.pipeline")

@dataclass
class TaskStep:
    raw_text: str
    order: int

class TaskPipeline:
    """Executes multi-step task chains (e.g. 'do X and then do Y')."""
    
    def __init__(self):
        # Conjunctions that indicate multiple commands
        self.split_words = [r'\baur\b', r'\band\b', r'\bphir\b', r'\bthen\b', r',']
        self.split_pattern = re.compile('|'.join(self.split_words), re.IGNORECASE)
        
    def parse_chain(self, text: str) -> List[TaskStep]:
        """Parse compound command into ordered steps."""
        # e.g., "volume 0 karo aur wifi band karo" -> ["volume 0 karo", "wifi band karo"]
        parts = self.split_pattern.split(text)
        
        steps = []
        order = 1
        for part in parts:
            part = part.strip()
            # If part is empty, it's just noise from splitting
            if len(part) > 0:
                steps.append(TaskStep(raw_text=part, order=order))
                order += 1
                
        return steps
        
    async def execute_chain(self, steps: List[TaskStep], router_func) -> Dict[str, Any]:
        """Execute all steps in order using the main router."""
        if not steps:
            return {"success": False, "response": "Koi task nahi mila."}
            
        if len(steps) == 1:
            # Single task, just route normally
            return await router_func(steps[0].raw_text)
            
        logger.info(f"Executing pipeline with {len(steps)} steps.")
        results = []
        combined_response = []
        
        for step in steps:
            logger.info(f"Pipeline Step {step.order}: {step.raw_text}")
            
            # Pass combined response so far as context history
            context_history = " ".join(combined_response) if combined_response else None
            
            result = await router_func(step.raw_text, context_history=context_history)
            results.append(result)
            if result.get("response"):
                combined_response.append(result["response"])
                
        # Simple combination logic for now
        return {
            "success": any(r.get("success") for r in results),
            "response": " Aur ".join(combined_response),
            "source": "pipeline",
            "details": results
        }

# Global singleton
pipeline = TaskPipeline()
