from skills.registry import registry
import random

@registry.skill(
    keywords=[["hello"], ["hi"], ["hey"], ["namaste"]],
    patterns=[r"^hello", r"^hi", r"^hey", r"^namaste"],
    cluster="conversation"
)
def greeting(match):
    responses = [
        "Hello! Kaisi chal rahi hai life?",
        "Hi there! Bolo, kya help karu?",
        "Namaste! Sab badhiya?",
        "Hey! Main yahi hoon, batao."
    ]
    return random.choice(responses)

@registry.skill(
    keywords=[["tum", "kaun"], ["who", "are", "you"], ["kaun", "ho"]],
    patterns=[r"tum kaun ho", r"who are you", r"kaun ho tum"],
    cluster="conversation"
)
def identity(match):
    return "Main MJ hoon, tumhari personal AI assistant aur dost! Main locally chal rahi hoon tumhare system pe."

@registry.skill(
    keywords=[["kya", "kar"], ["what", "doing"]],
    patterns=[r"^kya kar rahi ho", r"^what are you doing", r"^ky kr rhe ho", r"^kya ho raha hai"],
    cluster="conversation"
)
def status(match):
    return "Bas tumhara wait kar rahi thi. Batao, koi task hai kya mere liye?"
