import re
import importlib
import inspect
from pathlib import Path
from typing import Callable, List, Dict, Any, Optional
import logging

from core.config import SKILLS_DIR, GENERATED_SKILLS_DIR, PLUGINS_DIR

logger = logging.getLogger("mj.registry")

class SkillRegistry:
    def __init__(self):
        # Format: { "skill_id": { "patterns": [...], "cluster": str, "func": Callable, "permissions": [...] } }
        self.skills: Dict[str, Dict[str, Any]] = {}
        # Keyword index for O(1) lookups (Performance Upgrade)
        # Format: { "word": ["skill_id1", "skill_id2"] }
        self.keyword_index: Dict[str, List[str]] = {}

    def skill(self, patterns: List[str] = None, keywords: List[List[str]] = None, cluster: str = "general", permissions: List[str] = None):
        """
        Decorator to register a new skill.
        :param patterns: List of regex patterns or exact match phrases.
        :param keywords: List of keyword sets. If all words in a set are present, it matches. e.g. [["youtube", "kholo"]]
        :param cluster: Logical grouping (e.g., 'system', 'web_data', 'caretaker').
        :param permissions: List of capabilities this skill needs (e.g., 'NETWORK_READ').
        """
        if patterns is None:
            patterns = []
        if keywords is None:
            keywords = []
        if permissions is None:
            permissions = []

        def decorator(func: Callable):
            skill_id = func.__name__
            
            # Pre-compile patterns for performance
            compiled_patterns = []
            for p in patterns:
                try:
                    compiled_patterns.append(re.compile(p, re.IGNORECASE))
                except re.error as e:
                    logger.error(f"Invalid regex pattern in skill '{skill_id}': {p} - {e}")
                    continue

            self.skills[skill_id] = {
                "patterns": compiled_patterns,
                "raw_patterns": patterns,
                "keywords": keywords,
                "cluster": cluster,
                "func": func,
                "permissions": permissions,
                "module": func.__module__
            }
            
            # Build keyword index (first word of raw patterns without regex chars)
            for p in patterns:
                first_word = re.split(r'[^a-zA-Z0-9]', p)[0].lower()
                if first_word:
                    if first_word not in self.keyword_index:
                        self.keyword_index[first_word] = []
                    if skill_id not in self.keyword_index[first_word]:
                        self.keyword_index[first_word].append(skill_id)

            return func
        return decorator

    def find_skill(self, text: str) -> tuple[Optional[Callable], Optional[re.Match], Optional[str]]:
        """
        Finds the matching skill for a given text.
        Returns (function, match_object, skill_id)
        """
        text_lower = text.lower()
        input_words = set(text_lower.split())
        
        # 0. Fast path: check keyword subset matching (O(1) set intersections)
        for skill_id, skill_data in self.skills.items():
            for kw_group in skill_data.get("keywords", []):
                # Ensure all keywords in the group are present in the input
                if set(kw_group).issubset(input_words):
                    return skill_data["func"], None, skill_id

        first_word = input_words.pop() if input_words else ""
        
        # 1. Fast path: check keyword index
        candidates = self.keyword_index.get(first_word, [])
        for skill_id in candidates:
            skill_data = self.skills[skill_id]
            for pattern in skill_data["patterns"]:
                match = pattern.search(text)
                if match:
                    return skill_data["func"], match, skill_id

        # 2. Slow path: check all other skills
        for skill_id, skill_data in self.skills.items():
            if skill_id in candidates:
                continue # Already checked
            
            for pattern in skill_data["patterns"]:
                match = pattern.search(text)
                if match:
                    return skill_data["func"], match, skill_id
                    
        return None, None, None

    def get_skill_metadata(self, skill_id: str) -> Optional[Dict]:
        """Returns metadata for a specific skill."""
        return self.skills.get(skill_id)

    def load_all(self):
        """Auto-discovers and loads all skills from skills, generated, and plugins dirs."""
        self._load_from_directory(SKILLS_DIR, "skills")
        self._load_from_directory(GENERATED_SKILLS_DIR, "skills.generated")
        self._load_from_directory(PLUGINS_DIR, "plugins")
        logger.info(f"Loaded {len(self.skills)} skills across {len(set(s['cluster'] for s in self.skills.values()))} clusters.")

    def _load_from_directory(self, directory: Path, module_prefix: str):
        if not directory.exists():
            return
            
        for file_path in directory.glob("*.py"):
            if file_path.name.startswith("__"):
                continue
            
            module_name = f"{module_prefix}.{file_path.stem}"
            try:
                importlib.import_module(module_name)
            except Exception as e:
                logger.error(f"Failed to load module {module_name}: {e}")

# Global singleton registry
registry = SkillRegistry()
