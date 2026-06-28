import socket
import httpx
import subprocess
import speedtest
import re
from skills.registry import registry

@registry.skill(
    keywords=[["ip", "address"], ["mera", "ip"]],
    patterns=[r"my ip address", r"mera ip kya hai", r"what is my ip"],
    cluster="network"
)
def get_ip_address(match):
    # Local IP
    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
    except Exception:
        local_ip = "Unknown"
        
    # Public IP
    try:
        public_ip = httpx.get("https://api.ipify.org", timeout=3.0).text
    except Exception:
        public_ip = "Unknown"
        
    return f"Aapka Local IP {local_ip} hai aur Public IP {public_ip} hai."

@registry.skill(
    keywords=[["internet", "status"], ["network", "status"]],
    patterns=[r"internet chal raha hai", r"network status", r"am i connected"],
    cluster="network"
)
def get_network_status(match):
    try:
        # Try connecting to Google DNS to check internet
        socket.create_connection(("8.8.8.8", 53), timeout=3)
        return "Internet connected hai aur theek se chal raha hai."
    except OSError:
        pass
    return "Internet disconnected lag raha hai. Apna Wi-Fi check karein."

@registry.skill(
    keywords=[["wifi"], ["wi-fi"]],
    patterns=[r"wifi status", r"kaunsa wifi", r"which wifi"],
    cluster="network"
)
def get_wifi_status(match):
    try:
        output = subprocess.check_output(['netsh', 'wlan', 'show', 'interfaces'], text=True)
        ssid_match = re.search(r"SSID\s*:\s*(.*)", output)
        signal_match = re.search(r"Signal\s*:\s*(.*)", output)
        if ssid_match:
            ssid = ssid_match.group(1).strip()
            signal = signal_match.group(1).strip() if signal_match else "Unknown"
            return f"Aap '{ssid}' network se connected hain. Signal strength {signal} hai."
    except Exception:
        pass
    return "Wi-Fi ki detail nahi mil rahi. Shayad LAN use kar rahe hain ya disconnected hain."

@registry.skill(
    keywords=[["speed", "test"], ["internet", "speed"]],
    patterns=[r"internet speed check", r"run speed test", r"meri speed kitni hai"],
    cluster="network"
)
def get_internet_speed(match):
    try:
        st = speedtest.Speedtest()
        st.get_best_server()
        download = st.download() / 1_000_000
        upload = st.upload() / 1_000_000
        return f"Internet Speed: Download {download:.1f} Mbps, Upload {upload:.1f} Mbps."
    except Exception as e:
        return f"Speed test run nahi ho paaya: {e}"

@registry.skill(
    keywords=[["port", "check"]],
    patterns=[r"check port (\d+)", r"kya port (\d+) open hai"],
    cluster="network"
)
def check_port(match):
    try:
        port = int(match.group(1))
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1)
            result = s.connect_ex(('127.0.0.1', port))
            if result == 0:
                return f"Port {port} abhi open/in-use hai."
            else:
                return f"Port {port} abhi closed/free hai."
    except Exception:
        return "Port check nahi ho paaya."
