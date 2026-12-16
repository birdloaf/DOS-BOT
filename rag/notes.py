"""Saving confirmed notes. The .md file is the source of truth; rag/sync.py indexes the change
before the next search, so a saved note is searchable on your very next question."""
import re
from pathlib import Path

import config


def slugify(name: str) -> str:  # same rule as tools/make_stubs.py
    s = name.lower().replace("&", "and").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def _pieces(path: Path) -> list[str]:
    """Real notes already in a file (TODO stubs and blanks don't count)."""
    if not path.exists():
        return []
    parts = [p.strip() for p in path.read_text(encoding="utf-8").split("\n---\n")]
    return [p for p in parts if p and not p.upper().startswith("TODO")]


def _key(text: str) -> str:
    return re.sub(r"\W+", "", text.lower())  # for duplicate detection


def save_drafts(drafts: list[dict]) -> str:
    saved, skipped = 0, 0
    for d in drafts:
        kind = d["type"]
        slug = slugify(d["game"]) or "user-notes"  # system notes go to system/user-notes.md
        path = Path(config.NOTES_DIR) / kind / f"{slug}.md"
        path.parent.mkdir(parents=True, exist_ok=True)

        text = d["note"].strip() + (" (unverified)" if d.get("unverified") else "")
        pieces = _pieces(path)
        if any(_key(p) == _key(text) for p in pieces):
            skipped += 1
            continue

        path.write_text("\n---\n".join(pieces + [text]) + "\n", encoding="utf-8")
        saved += 1
    return f"Saved {saved} note(s)." + (f" Skipped {skipped} duplicate(s)." if skipped else "")
