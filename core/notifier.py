import logging
from plyer import notification
import threading

logger = logging.getLogger("mj.notifier")

class MJNotifier:
    """Multi-channel notification delivery system."""
    
    def __init__(self):
        self.app_name = "MJ Personal Assistant"
        # We can add sound alerts using pygame or winsound here later
        
    def toast(self, title: str, message: str):
        """Shows a Windows 10/11 toast notification."""
        try:
            # We run this in a thread so it doesn't block the async event loop
            threading.Thread(
                target=self._show_toast, 
                args=(title, message),
                daemon=True
            ).start()
        except Exception as e:
            logger.error(f"Failed to send toast notification: {e}")
            
    def _show_toast(self, title: str, message: str):
        notification.notify(
            title=title,
            message=message,
            app_name=self.app_name,
            timeout=5
        )

# Global singleton
notifier = MJNotifier()
