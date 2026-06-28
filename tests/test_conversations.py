import asyncio
import logging
import itertools
import random
from core.router import router
from skills.registry import registry

logging.basicConfig(level=logging.WARNING)  # reduce noise for large runs

# ---------------------------------------------------------------------------
# VARIATION BUILDING BLOCKS
# ---------------------------------------------------------------------------

POLITE_PREFIXES = [
    "", "please ", "bhai please ", "mj please ", "yaar ", "bhai ", "mj ",
    "arey ", "suno ", "ek baar ", "jaldi se ", "abhi ", "turant ", "zara ",
    "kya tum ", "kya aap ", "plz ", "pls ", "hey mj ", "ok mj ",
]

POLITE_SUFFIXES = [
    "", " please", " plz", " na", " yaar", " jaldi", " abhi", " turant",
    " kar do", " kar dena", " kardo", " karna", " kar de", "?", " ?", " na bhai",
]

FILLER_WORDS = ["", "thoda", "ek baar", "zara", "abhi", "turant", "jaldi se"]

TYPO_MAP = {
    "youtube": ["youtub", "yutube", "youtbe", "you tube", "utube"],
    "whatsapp": ["whatsap", "watsapp", "whats app", "whatassp", "wattsapp"],
    "battery": ["batery", "battry", "baterry", "battary"],
    "kholo": ["khol", "kholna", "khol do", "khol de", "open kar do"],
    "kitna": ["kitni", "kitnaa", "kitne"],
}

# ---------------------------------------------------------------------------
# INTENT TEMPLATES — base phrases per skill (seed corpus)
# ---------------------------------------------------------------------------

INTENT_TEMPLATES = {
    "greeting": [
        "hi", "hey", "hello", "hii", "heyy", "hellow", "namaste", "namaskar",
        "hey mj", "hi mj", "yo", "yo mj", "good morning", "good evening",
        "kaise ho", "kya haal hai", "sup", "whatsup",
    ],
    "open_youtube": [
        "youtube kholo", "youtube khol do", "youtube open karo", "youtube open kar do",
        "youtube app kholo", "youtube chalao", "youtube start karo",
        "youtube jaldi khol", "open youtube", "open youtube now", "launch youtube",
        "youtube par jao", "youtube on karo",
    ],
    "open_whatsapp": [
        "whatsapp kholo", "whatsapp khol do", "whatsapp open karo", "whatsapp open kar do",
        "whatsapp app kholo", "whatsapp chalao", "whatsapp start karo",
        "open whatsapp", "launch whatsapp", "whatsapp on karo",
    ],
    "get_battery": [
        "battery kitna hai", "battery kitni hai", "battery check karo", "battery batao",
        "laptop kitna charge hai", "phone kitna charge hai", "charge kitna bacha hai",
        "battery percentage batao", "battery status", "kitni battery bachi hai",
    ],
    "get_time": [
        "time kya hua hai", "time kya ho raha hai", "samay batao", "abhi time kya hai",
        "kitna baja hai", "abhi kitna baja hai", "current time batao", "time batao",
        "ghadi me kitna baja hai", "what time is it",
    ],
}

# ---------------------------------------------------------------------------
# VARIATION GENERATOR
# ---------------------------------------------------------------------------

def apply_typos(text: str) -> list[str]:
    """Generate typo'd variants of a phrase by substituting known words."""
    variants = [text]
    for word, typos in TYPO_MAP.items():
        if word in text:
            for typo in typos:
                variants.append(text.replace(word, typo))
    return variants


def generate_variants(base_phrase: str, limit: int) -> list[str]:
    """Combine prefixes, suffixes, fillers, and typos to explode one base
    phrase into many natural-sounding variants."""
    typo_variants = apply_typos(base_phrase)

    combos = itertools.product(POLITE_PREFIXES, typo_variants, FILLER_WORDS, POLITE_SUFFIXES)
    results = set()
    for prefix, phrase, filler, suffix in combos:
        parts = [p for p in (prefix.strip(), filler.strip()) if p]
        text = " ".join(parts + [phrase]).strip() if parts else phrase
        text = (text + suffix).strip()
        text = " ".join(text.split())  # normalize whitespace
        results.add(text)
        if len(results) >= limit:
            break
    return list(results)


def build_test_suite(target_total: int = 50000) -> list[tuple[str, str]]:
    """Build a balanced test suite across all intents totalling target_total cases."""
    intents = list(INTENT_TEMPLATES.keys())
    per_intent_total = target_total // len(intents)

    suite = []
    for intent, bases in INTENT_TEMPLATES.items():
        per_base = max(1, per_intent_total // len(bases))
        for base in bases:
            variants = generate_variants(base, per_base)
            suite.extend((v, intent) for v in variants)

    random.shuffle(suite)
    return suite

# ---------------------------------------------------------------------------
# TEST RUNNER (concurrent, batched, with progress + sampling on failure)
# ---------------------------------------------------------------------------

CONCURRENCY = 200          # parallel router.route() calls
SAMPLE_FAILURES_TO_SHOW = 50
PROGRESS_EVERY = 2000

async def run_single_case(sem: asyncio.Semaphore, text: str, expected_skill: str):
    async with sem:
        try:
            res = await router.route(text)
        except Exception as e:
            return text, expected_skill, f"error:{e}", False
        source = res.get("source", "")
        ok = source == f"skill:{expected_skill}"
        return text, expected_skill, source, ok


async def test_robustness():
    registry.load_all()

    print("\n--- Building 50,000+ case Intent Robustness Suite ---")
    test_cases = build_test_suite(target_total=50000)
    total = len(test_cases)
    print(f"Generated {total} test cases across {len(INTENT_TEMPLATES)} intents.\n")
    print("--- Running tests (this may take a while) ---")

    sem = asyncio.Semaphore(CONCURRENCY)
    tasks = [asyncio.create_task(run_single_case(sem, text, expected)) for text, expected in test_cases]

    passed = 0
    failed = 0
    failures = []
    per_intent_stats = {intent: {"pass": 0, "fail": 0} for intent in INTENT_TEMPLATES}

    for i, coro in enumerate(asyncio.as_completed(tasks), start=1):
        text, expected_skill, source, ok = await coro
        if ok:
            passed += 1
            per_intent_stats[expected_skill]["pass"] += 1
        else:
            failed += 1
            per_intent_stats[expected_skill]["fail"] += 1
            if len(failures) < SAMPLE_FAILURES_TO_SHOW:
                failures.append((text, expected_skill, source))

        if i % PROGRESS_EVERY == 0 or i == total:
            print(f"  ...progress: {i}/{total} ({passed} pass / {failed} fail so far)")

    print("\n--- Per-Intent Breakdown ---")
    for intent, stats in per_intent_stats.items():
        p, f = stats["pass"], stats["fail"]
        acc = (p / (p + f) * 100) if (p + f) else 0.0
        print(f"  {intent:15s} -> {p:6d} pass / {f:6d} fail  ({acc:5.1f}% accuracy)")

    if failures:
        print(f"\n--- Sample Failures (showing up to {SAMPLE_FAILURES_TO_SHOW}) ---")
        for text, expected, got in failures:
            print(f"[FAIL] '{text}' -> Expected: {expected}, Got: {got}")

    accuracy = (passed / total * 100) if total else 0.0
    print(f"\nTest Results: {passed} Passed, {failed} Failed out of {total} total. ({accuracy:.2f}% accuracy)")

    if failed > 0:
        raise AssertionError(f"{failed} intent matches failed out of {total}!")


if __name__ == "__main__":
    asyncio.run(test_robustness())
