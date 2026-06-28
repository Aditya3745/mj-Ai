from enum import Enum
import logging

logger = logging.getLogger("mj.permissions")

class Capability(Enum):
    NETWORK_READ = "network_read"     # Web scraping, API calls
    NETWORK_WRITE = "network_write"   # Sending emails, posting data
    FILE_READ = "file_read"           # Reading local files
    FILE_WRITE = "file_write"         # Modifying/deleting local files
    PROCESS_EXECUTE = "process_exec"  # Running OS commands/apps
    SYSTEM_CONTROL = "system_control" # Power, volume, brightness

class PermissionEnforcer:
    """Ensures skills only do what they are declared to do."""
    
    @staticmethod
    def check(skill_id: str, declared_permissions: list, requested_capability: Capability) -> bool:
        """
        Verify if a skill is allowed to perform an action.
        This would be called by core wrappers (e.g., the safe_request wrapper, safe_open wrapper).
        """
        if requested_capability.value in declared_permissions:
            return True
        
        logger.warning(f"Security Block: Skill '{skill_id}' attempted unauthorized action: {requested_capability.value}")
        return False
