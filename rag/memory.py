"""Memory helpers.

SHORT-TERM: the running conversation (State.history), kept by LangGraph's checkpointer for
the current thread. Gone when you quit or type /new. Only the last few turns are used.

LONG-TERM: durable facts about YOU (your setup, preferences), saved to disk and added to
every prompt. Only changed by explicit commands (/remember, /forget), never silently.
Your game notes are a separate, bigger knowledge base: notes = about games, memory = about you.
"""
from pathlib import Path

FACTS_FILE = Path("data/memory/profile.txt")
MAX_FACTS = 30
MAX_FACT_CHARS = 200


# ---------- short-term ----------
def recent(history: list[dict], n: int = 6) -> list[dict]:
    return history[-n:]


def format_history(history: list[dict], n: int = 4, width: int = 200) -> str:
    if not history:
        return "(none)"
    lines = []
    for turn in recent(history, n):
        lines.append(f"User: {turn['q'][:width]}")
        lines.append(f"Bot: {turn['a'][:width]}")
    return "\n".join(lines)


# ---------- long-term ----------
def load_facts() -> list[str]:
    if not FACTS_FILE.exists():
        return []
    lines = FACTS_FILE.read_text(encoding="utf-8").splitlines()
    return [ln.strip() for ln in lines if ln.strip()]


def _save(facts: list[str]) -> None:
    FACTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    FACTS_FILE.write_text("\n".join(facts) + ("\n" if facts else ""), encoding="utf-8")


def add_fact(text: str) -> str:
    text = " ".join(text.split())[:MAX_FACT_CHARS]
    if not text:
        return "Nothing to remember. Try: /remember I play on DOSBox Staging"
    facts = load_facts()
    if any(f.lower() == text.lower() for f in facts):
        return "Already remembered."
    if len(facts) >= MAX_FACTS:
        return f"Memory is full ({MAX_FACTS} facts). Use /forget <n> first."
    _save(facts + [text])
    return f"Remembered: {text}"


def forget_fact(arg: str) -> str:
    facts = load_facts()
    try:
        n = int(arg)
        gone = facts.pop(n - 1) if n >= 1 else None
    except (ValueError, IndexError):
        gone = None
    if gone is None:
        return "Give the number from /memory, e.g. /forget 2"
    _save(facts)
    return f"Forgot: {gone}"
