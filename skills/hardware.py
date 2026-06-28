import psutil
import platform
import time
from skills.registry import registry
from datetime import timedelta

def _bytes_to_gb(bytes_val):
    return round(bytes_val / (1024**3), 2)

@registry.skill(
    keywords=[["cpu"], ["processor"]],
    patterns=[r"cpu usage", r"cpu status", r"processor kaisa chal raha"],
    cluster="hardware"
)
def get_cpu_info(match):
    usage = psutil.cpu_percent(interval=0.5)
    cores = psutil.cpu_count(logical=True)
    return f"CPU Usage {usage}% hai. (Total {cores} logical cores active)."

@registry.skill(
    keywords=[["ram"], ["memory"]],
    patterns=[r"ram usage", r"memory status", r"kitni ram free hai"],
    cluster="hardware"
)
def get_ram_info(match):
    mem = psutil.virtual_memory()
    total_gb = _bytes_to_gb(mem.total)
    used_gb = _bytes_to_gb(mem.used)
    free_gb = _bytes_to_gb(mem.available)
    return f"RAM {mem.percent}% used hai. (Used: {used_gb}GB, Free: {free_gb}GB, Total: {total_gb}GB)."

@registry.skill(
    keywords=[["disk"], ["storage"], ["space"]],
    patterns=[r"disk usage", r"storage kitni hai", r"kitni space bachi"],
    cluster="hardware"
)
def get_disk_info(match):
    try:
        disk = psutil.disk_usage('/')
        total_gb = _bytes_to_gb(disk.total)
        used_gb = _bytes_to_gb(disk.used)
        free_gb = _bytes_to_gb(disk.free)
        return f"C: Drive pe {free_gb}GB space free hai out of {total_gb}GB. ({disk.percent}% used)."
    except Exception as e:
        return f"Disk info nahi mil paayi: {e}"

@registry.skill(
    keywords=[["uptime"], ["kab se on"]],
    patterns=[r"uptime", r"pc kab se on hai", r"system on time"],
    cluster="hardware"
)
def get_uptime(match):
    boot_time = psutil.boot_time()
    uptime_seconds = time.time() - boot_time
    uptime_str = str(timedelta(seconds=int(uptime_seconds)))
    return f"System pichle {uptime_str} se on hai."

@registry.skill(
    keywords=[["device", "info"], ["system", "info"]],
    patterns=[r"device info", r"system info", r"mere pc ke bare mein batao"],
    cluster="hardware"
)
def get_device_info(match):
    os_name = platform.system()
    os_release = platform.release()
    arch = platform.machine()
    hostname = platform.node()
    return f"Ye {hostname} hai, running {os_name} {os_release} ({arch})."
