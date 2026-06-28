import winreg
import os
import logging
from core.config import BASE_DIR

logger = logging.getLogger("mj.app_scanner")
APP_ENV_PATH = BASE_DIR / "app.env"

def expand_env_vars(path_str: str) -> str:
    """Expand environment variables in a path string."""
    if not isinstance(path_str, str):
        return path_str
    return os.path.expandvars(path_str)

def scan_and_save_apps():
    """Scans the Windows registry for installed applications and saves them to app.env."""
    apps = {}
    
    # 1. Check App Paths (Executables)
    keys_to_check = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths")
    ]
    
    for hkey, subkey_str in keys_to_check:
        try:
            with winreg.OpenKey(hkey, subkey_str) as key:
                for i in range(winreg.QueryInfoKey(key)[0]):
                    try:
                        app_key_name = winreg.EnumKey(key, i)
                        with winreg.OpenKey(key, app_key_name) as app_key:
                            try:
                                default_val, _ = winreg.QueryValueEx(app_key, None)
                                if default_val:
                                    name = app_key_name.lower().replace(".exe", "")
                                    apps[name] = expand_env_vars(default_val)
                            except OSError:
                                pass
                    except OSError:
                        pass
        except OSError:
            pass
            
    # Save to app.env
    try:
        with open(APP_ENV_PATH, "w", encoding="utf-8") as f:
            for name, path in apps.items():
                # Ensure no newlines in path
                safe_path = str(path).replace("\n", "").replace("\r", "")
                f.write(f"{name}={safe_path}\n")
        logger.info(f"Scanned and saved {len(apps)} apps to app.env")
    except Exception as e:
        logger.error(f"Failed to save app.env: {e}")

def get_app_path(app_name: str) -> str:
    """Retrieves an app path from app.env if it exists."""
    app_name = app_name.lower().replace(" ", "")
    if not APP_ENV_PATH.exists():
        return None
        
    with open(APP_ENV_PATH, "r", encoding="utf-8") as f:
        for line in f:
            if "=" in line:
                key, val = line.strip().split("=", 1)
                # Simple heuristic matching
                if key == app_name or app_name in key:
                    return val
    return None
