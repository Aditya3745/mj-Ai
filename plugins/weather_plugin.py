import logging
import httpx
from skills.registry import registry

logger = logging.getLogger("mj.plugins.weather")

def setup():
    """Initialization hook called by PluginLoader."""
    logger.info("Weather plugin initialized.")

@registry.skill(
    keywords=[["weather", "batao"], ["mausam", "kaisa", "hai"], ["weather", "today"]],
    patterns=[r"what is the weather", r"weather kaisa hai", r"mausam kaisa hai", r"weather batao"],
    cluster="weather"
)
def get_weather(match):
    """
    A simple weather plugin.
    Since we don't have an API key configured for OpenWeather, we return a mock response or use wttr.in.
    """
    try:
        # Using wttr.in for a quick, keyless weather check (format 3 = short text)
        response = httpx.get("https://wttr.in/?format=3", timeout=5.0)
        if response.status_code == 200:
            return f"Aaj ka mausam: {response.text.strip()}"
        return "Mausam ki jankari nahi mil pa rahi."
    except Exception as e:
        logger.error(f"Weather API Error: {e}")
        return "Bahar dekho, net nahi chal raha."
