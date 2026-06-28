import logging
import requests
from bs4 import BeautifulSoup
from typing import Optional
import asyncio
from concurrent.futures import ThreadPoolExecutor

logger = logging.getLogger("mj.scraper")

class ResilientScraper:
    """Fetches real-time data from the web when offline KB lacks answers."""
    
    def __init__(self):
        self.executor = ThreadPoolExecutor(max_workers=3)
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) MJ/1.0"
        }
        
    def _fetch_sync(self, query: str) -> Optional[str]:
        """Synchronously fetch data from a search engine or specific site."""
        # Simple DuckDuckGo HTML search for testing
        url = f"https://html.duckduckgo.com/html/?q={requests.utils.quote(query)}"
        try:
            res = requests.get(url, headers=self.headers, timeout=5)
            res.raise_for_status()
            
            soup = BeautifulSoup(res.text, "lxml")
            # Extract snippets from DDG results
            results = soup.find_all("a", class_="result__snippet", limit=3)
            if results:
                snippets = [r.get_text(strip=True) for r in results]
                return "\n".join(snippets)
            return None
        except Exception as e:
            logger.error(f"Scraper failed for query '{query}': {e}")
            return None
            
    async def fetch(self, query: str) -> Optional[str]:
        """Asynchronously fetches live data."""
        logger.info(f"Scraping live web for: {query}")
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(self.executor, self._fetch_sync, query)

# Global singleton
scraper = ResilientScraper()
