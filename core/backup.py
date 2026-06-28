import shutil
import zipfile
import logging
from pathlib import Path
from datetime import datetime
from core.config import DATA_DIR, BASE_DIR

logger = logging.getLogger("mj.backup")

class BackupManager:
    """Handles secure backup and export of MJ's knowledge base and state."""
    
    def __init__(self):
        self.backup_dir = BASE_DIR / "backups"
        self.backup_dir.mkdir(exist_ok=True)
        
    def export_data(self) -> str:
        """Compresses the data directory into a secure zip archive."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_path = self.backup_dir / f"mj_backup_{timestamp}.zip"
        
        try:
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file_path in DATA_DIR.rglob("*"):
                    if file_path.is_file():
                        arcname = file_path.relative_to(DATA_DIR)
                        zipf.write(file_path, arcname)
                        
            logger.info(f"Data successfully backed up to {zip_path}")
            return str(zip_path)
        except Exception as e:
            logger.error(f"Backup failed: {e}")
            return ""

# Global singleton
backup_manager = BackupManager()
