from skills.registry import registry
from core.sandbox import sandbox
import re

@registry.skill(
    patterns=[r"calculate (.+)", r"math (.+)", r"kitna hota hai (.+)"],
    cluster="utility"
)
def calculate_math(match):
    """Safely calculates a math expression."""
    expression = match.group(1).strip()
    # Clean expression: remove words, keep only math chars
    clean_expr = re.sub(r'[^0-9+\-*/(). ]', '', expression)
    
    if not clean_expr:
        return "Kuch samajh nahi aaya, sirf numbers aur operators use karo."
        
    try:
        result = sandbox.eval_expr(clean_expr)
        return f"Iska answer hai: {result}"
    except Exception as e:
        return "Ye calculate karne mein problem hui."
