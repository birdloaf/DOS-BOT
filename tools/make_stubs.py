"""Creates an empty note file per game per type (cheats/tips) from tools/games.txt.
Existing files are never overwritten. Stubs start with TODO, so ingest skips them.
Run from the project folder:  python tools/make_stubs.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "data" / "notes"


def slugify(name: str) -> str:
    s = name.lower().replace("&", "and").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def main():
    lines = (HERE / "games.txt").read_text(encoding="utf-8").splitlines()
    games = [g.strip() for g in lines if g.strip() and not g.startswith("#")]
    made = 0
    for kind in ("cheats", "tips"):
        folder = ROOT / kind
        folder.mkdir(parents=True, exist_ok=True)
        for g in games:
            path = folder / f"{slugify(g)}.md"
            if not path.exists():
                path.write_text(
                    f"TODO: add {kind} for {g}. One {kind[:-1]} per chunk, separated by a line with ---\n",
                    encoding="utf-8",
                )
                made += 1
    print(f"{len(games)} games listed, {made} new stub files created.")


if __name__ == "__main__":
    main()
