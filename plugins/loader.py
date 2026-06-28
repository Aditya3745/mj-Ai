import importlib
import pkgutil
import logging
from pathlib import Path
from core.config import BASE_DIR

logger = logging.getLogger("mj.plugins")

class PluginLoader:
    """Dynamically loads external modules/APIs as MJ plugins."""
    
    def __init__(self):
        self.plugins_dir = BASE_DIR / "plugins"
        self.plugins_dir.mkdir(exist_ok=True)
        # Ensure it's a python package
        (self.plugins_dir / "__init__.py").touch(exist_ok=True)
        self.loaded_plugins = {}
        
    def load_all(self):
        """Discovers and imports all python files in the plugins directory."""
        logger.info("Scanning for external plugins...")
        
        for file_path in self.plugins_dir.glob("*.py"):
            if file_path.name == "__init__.py":
                continue
                
            module_name = f"plugins.{file_path.stem}"
            try:
                module = importlib.import_module(module_name)
                # If plugin has a setup() function, call it
                if hasattr(module, "setup"):
                    module.setup()
                self.loaded_plugins[file_path.stem] = module
                logger.info(f"Successfully loaded plugin: {file_path.stem}")
            except Exception as e:
                logger.error(f"Failed to load plugin {file_path.stem}: {e}")

# Global singleton
plugin_loader = PluginLoader()
