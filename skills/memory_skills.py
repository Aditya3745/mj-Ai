from skills.registry import registry
from core.memory import memory
import re

@registry.skill(
    keywords=[["remember", "that"], ["yaad", "rakhna"]],
    patterns=[r"remember that (.+)", r"yaad rakhna ki (.+)", r"yaad rakhna (.+)"],
    cluster="memory"
)
def remember_fact(match):
    fact = match.group(1).strip()
    # Basic pronoun conversion: my -> your, I am -> you are
    # This ensures that when user says "my dog is bruno", MJ stores "user's dog is bruno"
    # To keep it simple, we just save the fact and rely on Ollama to understand context
    
    # Simple substitution
    substitutions = {
        r"\bmy\b": "user's",
        r"\bi am\b": "user is",
        r"\bi'm\b": "user is",
        r"\bmera\b": "user ka",
        r"\bmeri\b": "user ki",
        r"\bmujhe\b": "user ko"
    }
    
    saved_fact = fact
    for pattern, repl in substitutions.items():
        saved_fact = re.sub(pattern, repl, saved_fact, flags=re.IGNORECASE)
        
    success = memory.save_fact(saved_fact)
    if success:
        return f"Theek hai, main yaad rakhunga: {saved_fact}"
    else:
        return "Sorry, main ye save nahi kar paaya."

@registry.skill(
    keywords=[["what", "did", "i", "tell"], ["kya", "bataya", "tha"]],
    patterns=[r"what did i tell you about (.+)", r"maine tumhe (.+) ke bare mein kya bataya tha"],
    cluster="memory"
)
def recall_fact(match):
    topic = match.group(1).strip()
    facts = memory.retrieve_relevant_facts(topic)
    
    if facts:
        response = f"Mujhe {topic} ke baare mein ye yaad hai:\n"
        for i, fact in enumerate(facts, 1):
            response += f"{i}. {fact}\n"
        return response
    else:
        return f"Mujhe {topic} ke baare mein abhi kuch yaad nahi hai."
