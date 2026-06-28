import psutil
from skills.registry import registry
from core.notifier import notifier

def _bytes_to_mb(bytes_val):
    return round(bytes_val / (1024 * 1024), 2)

@registry.skill(
    keywords=[["close"], ["kill"], ["band", "karo"]],
    patterns=[r"^close (.+)$", r"^kill (.+)$", r"^(.+) band karo$"],
    cluster="processes"
)
def close_app(match):
    app_name = match.group(1).strip().lower()
    
    # Try to find and kill the process
    killed = 0
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            if app_name in proc.info['name'].lower():
                proc.kill()
                killed += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
            
    if killed > 0:
        notifier.toast(title="MJ System", message=f"{app_name} ko close kar diya.")
        return f"{app_name} ke {killed} process band kar diye."
    return f"Sorry, mujhe {app_name} ka koi process nahi mila."

@registry.skill(
    keywords=[["running", "apps"], ["background", "apps"], ["kaun", "se", "app"]],
    patterns=[r"list running apps", r"background apps", r"kaun se app chal rahe hain"],
    cluster="processes"
)
def list_running_apps(match):
    # Get top 5 memory consuming processes
    processes = []
    for proc in psutil.process_iter(['name', 'memory_info']):
        try:
            mem = proc.info['memory_info'].rss
            processes.append((proc.info['name'], mem))
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
            
    # Sort by memory descending
    processes.sort(key=lambda x: x[1], reverse=True)
    
    # Filter out common background services to show real apps
    ignore_list = ['svchost.exe', 'system', 'registry', 'memory compression']
    
    top_apps = []
    seen = set()
    for name, mem in processes:
        if name.lower() not in ignore_list and name.lower() not in seen:
            top_apps.append((name, mem))
            seen.add(name.lower())
        if len(top_apps) >= 5:
            break
            
    res = "Ye top heavy apps chal rahe hain:\n"
    for name, mem in top_apps:
        res += f"- {name} ({_bytes_to_mb(mem)} MB)\n"
        
    return res
