"""Catalog agent: answers "which games do you have tips/cheats on?" straight from the note files.
No LLM and no vector search, so nothing can be made up. (Similarity search only returns the
top few chunks, so it can never answer 'list everything' questions reliably.)
"""
import re
from pathlib import Path

import config
from state import State

KINDS = ("cheats", "tips")


def games_with_notes() -> dict[str, list[str]]:
    """Games that have at least one real note per type. TODO stubs don't count."""
    found = {}
    for kind in KINDS:
        games = []
        for path in sorted((Path(config.NOTES_DIR) / kind).glob("*.md")):
            pieces = [p.strip() for p in path.read_text(encoding="utf-8").split("\n---\n")]
            if any(p and not p.upper().startswith("TODO") for p in pieces):
                games.append(path.stem)
        found[kind] = games
    return found


def _pretty(slug: str) -> str:
    return slug.replace("-", " ").title()


def catalog_node(state: State) -> State:
    q = (state.get("query") or state["question"]).lower()
    wanted = [k for k in KINDS if re.search(rf"\b{k[:-1]}s?\b", q)]  # 'tip'/'tips', 'cheat'/'cheats'
    found = games_with_notes()
    sections = []
    for kind in wanted or KINDS:
        games = found[kind]
        body = ", ".join(_pretty(g) for g in games) or "none yet"
        sections.append(f"{kind.capitalize()} ({len(games)} games):\n{body}")
    answer = "\n\n".join(sections) + "\n\nAsk about any of them, e.g. 'doom tips'."
    return {"answer": answer, "history": [{"q": state["question"], "a": answer}]}
