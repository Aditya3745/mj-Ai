import psutil
import threading
import time
import logging

logger = logging.getLogger("mj.resilience")

class Watchdog:
    """Monitors MJ's internal health and system resources."""
    
    def __init__(self):
        self.is_running = False
        self.monitor_thread = None
        
    def start(self):
        self.is_running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logger.info("Resilience Watchdog started.")
        
    def stop(self):
        self.is_running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2)
            
    def _monitor_loop(self):
        while self.is_running:
            try:
                # Check Memory (Optimized for 8GB RAM goal)
                memory = psutil.virtual_memory()
                if memory.percent > 90.0:
                    logger.warning(f"CRITICAL: High RAM usage ({memory.percent}%). Attempting to free resources.")
                    self._free_resources()
                    
                # Check CPU
                cpu = psutil.cpu_percent(interval=None)
                if cpu > 95.0:
                    logger.warning(f"CRITICAL: High CPU usage ({cpu}%).")
                    
            except Exception as e:
                logger.error(f"Watchdog error: {e}")
                
            time.sleep(10) # Check every 10 seconds
            
    def _free_resources(self):
        """Attempts to garbage collect or kill non-essential scrapers/skills."""
        import gc
        gc.collect()
        # Future: Kill stale python scraper processes

# Global singleton
watchdog = Watchdog()
