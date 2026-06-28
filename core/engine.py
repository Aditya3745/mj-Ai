import asyncio
import logging
from rich.console import Console

from core.router import router
from core.pipeline import pipeline
from core.empathy import empathy
from skills.registry import registry
from rag.offline_kb import kb
from voice.speaker import speaker
from core.resilience import watchdog
from core.proactive import proactive_engine
from plugins.loader import plugin_loader
from core.config import WAKE_WORD
from core.app_scanner import scan_and_save_apps

# Setup minimal logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler("mj.log"), logging.StreamHandler()]
)

logger = logging.getLogger("mj.engine")
console = Console()

class MJEngine:
    """The central brain and orchestration loop of MJ."""
    
    def __init__(self):
        self.is_running = False
        
    async def initialize(self):
        """Startup sequence."""
        console.print("[bold purple]MJ is waking up...[/bold purple]")
        
        # Load all skills and plugins
        registry.load_all()
        plugin_loader.load_all()
        
        # Initialize offline KB and RAG
        kb.load_facts()
        
        # Scan and save installed apps to app.env
        scan_and_save_apps()
        
        # Start background engines
        watchdog.start()
        proactive_engine.start()
        
        self.is_running = True
        console.print("[bold green]MJ is ready![/bold green] (Type 'exit' to quit)")
        
    async def process_query(self, text: str) -> str:
        """Process a single query through the pipeline and router."""
        try:
            steps = pipeline.parse_chain(text)
            result = await pipeline.execute_chain(steps, router.route)
            
            # Apply empathy adjustment based on original input text
            final_response = empathy.adjust_response(text, result.get("response", "Error processing request."))
            return final_response
            
        except Exception as e:
            logger.error(f"Engine caught error: {e}", exc_info=True)
            return "Mujhe samajh nahi aaya, kuch gadbad ho gayi."

    async def run_cli_loop(self):
        """A simple REPL loop for testing via CLI."""
        await self.initialize()
        
        while self.is_running:
            try:
                # Read input synchronously in this basic loop
                # In production, this would be an async stream from Web UI or Voice
                user_input = input(f"\n[You]: ").strip()
                
                if user_input.lower() in ['exit', 'quit', 'bye']:
                    console.print("[bold purple]MJ:[/bold purple] Bye! Apna khayal rakhna.")
                    self.is_running = False
                    break
                    
                if user_input:
                    response = await self.process_query(user_input)
                    console.print(f"[bold purple]MJ:[/bold purple] {response}")
                    
                    # Speak the response (if enabled)
                    # We run it in executor or directly depending on blocking behavior.
                    # pyttsx3 is blocking, so we'll just call it for now.
                    speaker.speak(response)
                    
            except KeyboardInterrupt:
                console.print("\n[bold purple]MJ:[/bold purple] Bye!")
                speaker.speak("Bye! Apna khayal rakhna.")
                break
            except Exception as e:
                logger.error(f"CLI Loop Error: {e}")

if __name__ == "__main__":
    engine = MJEngine()
    asyncio.run(engine.run_cli_loop())
