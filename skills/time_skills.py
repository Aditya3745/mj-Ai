import datetime
import threading
import time
import re
try:
    import zoneinfo
except ImportError:
    from backports import zoneinfo # Python < 3.9

from skills.registry import registry
from core.notifier import notifier

@registry.skill(
    keywords=[["time"], ["samay"]],
    patterns=[r"time kya ho", r"what is the time", r"time please", r"time ky", r"samay kya", r"^time$"],
    cluster="time"
)
def get_local_time(match):
    now = datetime.datetime.now().strftime("%I:%M %p")
    return f"Abhi time {now} ho raha hai."

@registry.skill(
    keywords=[["time", "in"], ["time", "hai"]],
    patterns=[r"time in (.+)", r"(.+) me time kya hai", r"what is the time in (.+)"],
    cluster="time"
)
def get_world_time(match):
    city = match.group(1).strip().lower()
    
    # Very basic timezone mapping for common cities
    city_map = {
        "london": "Europe/London",
        "new york": "America/New_York",
        "tokyo": "Asia/Tokyo",
        "dubai": "Asia/Dubai",
        "paris": "Europe/Paris",
        "sydney": "Australia/Sydney",
        "california": "America/Los_Angeles",
        "india": "Asia/Kolkata",
        "delhi": "Asia/Kolkata",
        "mumbai": "Asia/Kolkata",
    }
    
    tz_str = city_map.get(city)
    if not tz_str:
        return f"Sorry, {city} ka timezone mujhe nahi pata."
        
    try:
        tz = zoneinfo.ZoneInfo(tz_str)
        now = datetime.datetime.now(tz).strftime("%I:%M %p")
        return f"{city.title()} mein abhi time {now} ho raha hai."
    except Exception as e:
        return f"Time nikalne me dikkat aayi: {e}"

def _run_timer(seconds, label):
    time.sleep(seconds)
    notifier.toast(title="MJ Timer Finished ⏱️", message=f"Aapka {label} ka timer khatam ho gaya!")

@registry.skill(
    keywords=[["timer"]],
    patterns=[r"set a timer for (\d+) (second|seconds|minute|minutes|min)", r"(\d+) (second|minute|min) ka timer lagao"],
    cluster="time"
)
def set_timer(match):
    amount = int(match.group(1))
    unit = match.group(2).lower()
    
    if "minute" in unit or "min" in unit:
        seconds = amount * 60
        label = f"{amount} minute"
    else:
        seconds = amount
        label = f"{amount} second"
        
    if seconds <= 0 or seconds > 3600:
        return "Please 1 second se 1 ghante tak ka timer lagayein."
        
    # Start timer thread
    t = threading.Thread(target=_run_timer, args=(seconds, label), daemon=True)
    t.start()
    
    return f"Theek hai, {label} ka timer shuru kar diya hai!"
