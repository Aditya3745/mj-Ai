from skills.registry import registry
import datetime
import os
import winreg




@registry.skill(
    keywords=[["ping"], ["are", "you", "there"], ["sun", "rahi", "ho"]],
    patterns=[r"ping", r"are you there", r"kya tum sun rahi ho"],
    cluster="system"
)
def ping(match):
    return "Haan, main yahi hoon. Boliye!"

import webbrowser
from core.notifier import notifier
from core.app_scanner import get_app_path

def open_app_or_web(protocol, web_url, app_name):
    """Tries to open the app via registry path or protocol, falls back to web if not installed."""
    # 1. Check if we found the executable path in the registry scan
    app_path = get_app_path(app_name)
    if app_path and os.path.exists(app_path):
        try:
            os.startfile(app_path)
            notifier.toast(title="MJ System", message=f"{app_name} app khol diya!")
            return f"{app_name} app khol diya hai, enjoy!"
        except OSError as e:
            pass # Fall back to protocol/web if startfile fails

    # 2. Check if a URL protocol is registered
    try:
        if protocol:
            key = winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, protocol)
            winreg.CloseKey(key)
            os.startfile(f"{protocol}:")
            notifier.toast(title="MJ System", message=f"{app_name} app khol diya!")
            return f"{app_name} app khol diya hai, enjoy!"
    except OSError:
        pass

    # 3. Fallback to Web Browser
    if web_url:
        webbrowser.open(web_url)
        notifier.toast(title="MJ System", message=f"{app_name} web khol diya!")
        return f"{app_name} khol diya hai, enjoy!"
        
    return f"Sorry, {app_name} system mein nahi mila."

@registry.skill(
    keywords=[["youtube", "kholo"], ["youtube", "open"]],
    patterns=[r"open youtube", r"youtube kholo"],
    cluster="system"
)
def open_youtube(match):
    """Opens YouTube app if installed, otherwise in browser."""
    return open_app_or_web("youtube", "https://www.youtube.com", "YouTube")

import psutil

@registry.skill(
    keywords=[["battery"], ["charge"]],
    cluster="system"
)
def get_battery(match):
    battery = psutil.sensors_battery()
    if battery:
        plugged = "Charge ho rahi hai" if battery.power_plugged else "Plugged in nahi hai"
        return f"Battery abhi {battery.percent}% hai. ({plugged})."
    return "Battery ki info nahi mil rahi."

@registry.skill(
    keywords=[["whatsapp", "kholo"], ["whatsapp", "open"]],
    cluster="system"
)
def open_whatsapp(match):
    """Opens WhatsApp app if installed, otherwise in browser."""
    return open_app_or_web("whatsapp", "https://web.whatsapp.com", "WhatsApp")

@registry.skill(
    patterns=[r"^open (.+)$", r"^(.+) kholo$"],
    cluster="system"
)
def open_any_app(match):
    """Generic fallback to open any scanned app from the registry."""
    app_name = match.group(1).strip()
    # Skip hardcoded ones if they somehow fall through
    if app_name.lower() in ["youtube", "whatsapp"]:
        return "Ye to pehle se handled hai."
        
    return open_app_or_web(None, None, app_name)

import pyautogui
import ctypes

@registry.skill(
    keywords=[["volume", "up"], ["volume", "badhao"], ["awaz", "badhao"]],
    patterns=[r"volume up", r"volume badhao", r"awaz badhao"],
    cluster="system"
)
def volume_up(match):
    pyautogui.press('volumeup', presses=5)
    return "Volume badha diya hai."

@registry.skill(
    keywords=[["volume", "down"], ["volume", "kam"], ["awaz", "kam"]],
    patterns=[r"volume down", r"volume kam karo", r"awaz kam karo"],
    cluster="system"
)
def volume_down(match):
    pyautogui.press('volumedown', presses=5)
    return "Volume kam kar diya hai."

@registry.skill(
    keywords=[["mute"], ["volume", "mute"], ["awaz", "band"]],
    patterns=[r"mute", r"mute volume", r"awaz band karo"],
    cluster="system"
)
def volume_mute(match):
    pyautogui.press('volumemute')
    return "System mute kar diya."

@registry.skill(
    keywords=[["lock", "pc"], ["lock", "screen"], ["screen", "lock"]],
    patterns=[r"lock pc", r"lock screen", r"mera system lock karo"],
    cluster="system"
)
def lock_screen(match):
    # Windows API to lock workstation
    ctypes.windll.user32.LockWorkStation()
    return "Aapka PC lock kar diya hai."

import pyperclip

@registry.skill(
    keywords=[["read", "clipboard"], ["clipboard", "batao"]],
    patterns=[r"read clipboard", r"clipboard par kya hai"],
    cluster="system"
)
def read_clipboard(match):
    text = pyperclip.paste()
    if text:
        return f"Clipboard mein ye copy kiya hua hai: {text}"
    return "Clipboard abhi khali hai."

from core.config import DATA_DIR
import os

@registry.skill(
    keywords=[["screenshot"], ["take", "screenshot"], ["screen", "capture"]],
    patterns=[r"take a screenshot", r"screenshot lo", r"screen capture karo"],
    cluster="system"
)
def take_screenshot(match):
    filename = f"screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    filepath = DATA_DIR / filename
    pyautogui.screenshot(str(filepath))
    return f"Screenshot save ho gaya hai: {filename}"

