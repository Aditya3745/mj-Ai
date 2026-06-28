import asyncio
import logging
from datetime import datetime
from typing import List, Callable, Dict
import time

logger = logging.getLogger("mj.proactive")

class ProactiveEngine:
    """Allows MJ to act autonomously based on time, events, or environmental triggers."""
    
    def __init__(self):
        self.is_running = False
        self.scheduled_tasks: List[Dict] = []
        
    def schedule(self, interval_seconds: int, action: Callable, name: str):
        """Schedule an action to run repeatedly in the background."""
        self.scheduled_tasks.append({
            "name": name,
            "interval": interval_seconds,
            "action": action,
            "last_run": time.time()
        })
        logger.info(f"Scheduled proactive task: {name} every {interval_seconds}s")
        
    async def _run_loop(self):
        while self.is_running:
            now = time.time()
            for task in self.scheduled_tasks:
                if now - task["last_run"] >= task["interval"]:
                    logger.info(f"Executing proactive task: {task['name']}")
                    try:
                        # Actions can be sync or async
                        if asyncio.iscoroutinefunction(task["action"]):
                            await task["action"]()
                        else:
                            task["action"]()
                    except Exception as e:
                        logger.error(f"Error in proactive task '{task['name']}': {e}")
                    finally:
                        task["last_run"] = now
                        
            await asyncio.sleep(5) # Check schedule every 5 seconds
            
    def start(self):
        self.is_running = True
        # Since this uses asyncio, it needs to be added as a task to the running loop
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(self._run_loop())
            logger.info("Proactive Engine started.")
        except RuntimeError:
            logger.error("Could not start Proactive Engine: No running event loop.")
            
    def stop(self):
        self.is_running = False

# Global singleton
proactive_engine = ProactiveEngine()
