from skills.registry import registry
from evolution.engine import evolution_engine
import asyncio

@registry.skill(
    patterns=[r"create skill (.+)", r"learn to (.+)", r"naya skill banao (.+)"],
    cluster="system"
)
def trigger_evolution(match):
    """Triggers the evolution engine to write a new skill."""
    request = match.group(1).strip()
    
    # Generate a simple slug for the skill name
    skill_name = "skill_" + "".join(c if c.isalnum() else "_" for c in request)[:20].strip("_")
    
    # We must run this async inside the sync skill handler, or return a placeholder
    # Since our router is async, we can actually return coroutines from skills.
    # But for now, let's return a string that the router will await if it is a coroutine.
    # Let's wrap it in an async function.
    
    async def run_evolution():
        return await evolution_engine.create_skill(request, skill_name)
        
    # The router in core/router.py currently doesn't await skill responses.
    # We will just run it synchronously using asyncio.run if there is no running loop,
    # or create a background task. 
    # For a robust solution, we run it as a task.
    asyncio.create_task(evolution_engine.create_skill(request, skill_name))
    
    return f"Okay, main background mein '{request}' ke liye naya skill bana rahi hoon. Ek minute ruko."
