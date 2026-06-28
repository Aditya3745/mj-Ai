import ast
import logging
from pathlib import Path

from core.config import GENERATED_SKILLS_DIR
from llm.ollama import llm_engine
from skills.registry import registry

logger = logging.getLogger("mj.evolution")

class EvolutionEngine:
    """Developer & Debugger agent that allows MJ to write and upgrade her own skills."""
    
    def __init__(self):
        self.system_prompt = """
        You are MJ's internal Developer Agent. 
        Your task is to write a single Python function that acts as a new skill for MJ.
        
        RULES:
        1. You must use the @registry.skill decorator.
        2. You must return ONLY raw python code. No markdown, no explanations.
        3. The function must take `match` as an argument and return a string.
        
        EXAMPLE:
        from skills.registry import registry
        
        @registry.skill(patterns=[r"say hi", r"hello"], cluster="generated")
        def say_hello(match):
            return "Hi there!"
        """
        
    async def create_skill(self, request: str, skill_name: str) -> str:
        """Uses LLM to write a new skill, validates it, and hot-reloads."""
        logger.info(f"Evolution Engine triggered: Creating skill '{skill_name}' for request: {request}")
        
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": f"Write a skill named {skill_name} that does this: {request}"}
        ]
        
        # 1. Generate Code
        raw_code = await llm_engine.chat(messages)
        
        # Clean markdown if LLM disobeyed
        if "```python" in raw_code:
            raw_code = raw_code.split("```python")[1].split("```")[0].strip()
        elif "```" in raw_code:
            raw_code = raw_code.split("```")[1].split("```")[0].strip()
            
        # 2. Validate Code (AST Parsing)
        if not self._validate_syntax(raw_code):
            return "Evolution Failed: Syntax error in generated code."
            
        # 3. Save to disk
        file_path = GENERATED_SKILLS_DIR / f"{skill_name}.py"
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(raw_code)
        except Exception as e:
            logger.error(f"Evolution Error writing file: {e}")
            return "Evolution Failed: Could not write file."
            
        # 4. Hot Reload
        try:
            registry.load_all() # Re-triggers module loading
            return f"Evolution Success! New skill '{skill_name}' installed and hot-reloaded."
        except Exception as e:
            # Rollback on failure
            file_path.unlink(missing_ok=True)
            logger.error(f"Evolution Error loading module: {e}")
            return "Evolution Failed: Module crashed during load. Rolled back."

    def _validate_syntax(self, code: str) -> bool:
        """Ensures the LLM output is actually valid Python."""
        try:
            ast.parse(code)
            return True
        except SyntaxError as e:
            logger.error(f"Syntax error in generated code: {e}")
            return False

# Global singleton
evolution_engine = EvolutionEngine()
