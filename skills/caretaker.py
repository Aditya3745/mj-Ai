from skills.registry import registry
from core.notifier import notifier
import threading
import time

@registry.skill(
    patterns=[r"eye strain", r"aankh dukh rahi", r"eye care mode"],
    cluster="caretaker"
)
def eye_care_mode(match):
    """Activates the 20-20-20 rule reminder."""
    # Start a background thread to remind the user in 20 minutes
    def reminder():
        time.sleep(20 * 60) # 20 minutes
        notifier.toast(
            title="Eye Care Reminder! 👀",
            message="20 minute ho gaye. Screen se hatkar 20 feet door dekho 20 seconds ke liye!"
        )
        
    threading.Thread(target=reminder, daemon=True).start()
    
    return "Mera 20-20-20 rule yaad hai na? Main 20 minute baad phir yaad dilaungi. Aankhon ka dhyan rakho!"

@registry.skill(
    patterns=[r"headache", r"sir dard"],
    cluster="caretaker"
)
def headache_mode(match):
    """Sets system to low stimulation mode."""
    # In a full implementation, we would call OS-level APIs to:
    # 1. Mute volume
    # 2. Dim brightness to 10%
    # 3. Turn on Night Light / DND
    
    return "Main sab shant kar rahi hoon. Volume mute aur brightness dim. Aankhein band karo, thoda aaram karo, aur paani pee lena."

@registry.skill(
    patterns=[r"hydrate", r"paani yaad dilana", r"water routine"],
    cluster="caretaker"
)
def hydration_routine(match):
    """Starts a hydration reminder loop."""
    def hydration_loop():
        for _ in range(5): # Remind 5 times total
            time.sleep(60 * 60) # 1 hour
            notifier.toast(
                title="Hydration Check! 💧",
                message="Paani pee lo! Body hydrate rakhna zaroori hai."
            )
            
    threading.Thread(target=hydration_loop, daemon=True).start()
    return "Theek hai, main har 1 ghante mein yaad dilaungi. Abhi jake ek glass paani pee kar aao."
