"""Tiny game-name matcher: plain string matching against note file names + aliases. No LLM."""
import re
from pathlib import Path

import config

GAME_FOLDERS = ("cheats", "tips")  # 'system' notes are not tied to a game

# alias (what people type) -> file slug (the note file name without .md)
# Add your own lines here. Aliases pointing at a slug with no note file are ignored.
ALIASES = {
    "simcity 2k": "simcity-2000",
    "sim city 2k": "simcity-2000",
    "sc2k": "simcity-2000",
    "sc2000": "simcity-2000",
    "sc1": "simcity",
    "keen": "commander-keen",
    "c&c": "command-and-conquer",
    "cnc": "command-and-conquer",
    "mk": "mortal-kombat",
    "kq6": "kings-quest-6",
    "kings quest vi": "kings-quest-6",
    "sq4": "space-quest-4",
    "space quest iv": "space-quest-4",
    "doom ii": "doom-2",
    "wolf3d": "wolfenstein-3d",
    "wolfenstein": "wolfenstein-3d",
    "duke3d": "duke-nukem-3d",
    "duke 3d": "duke-nukem-3d",
    "duke 2": "duke-nukem-2",
    "xcom": "x-com-ufo-defense",
    "x com": "x-com-ufo-defense",
    "nfs": "the-need-for-speed",
    "need for speed": "the-need-for-speed",
    "lsl": "leisure-suit-larry",
    "larry": "leisure-suit-larry",
    "monkey island": "the-secret-of-monkey-island",
    "indiana jones": "indiana-jones-and-the-fate-of-atlantis",
    "sam & max": "sam-and-max-hit-the-road",
    "sam and max": "sam-and-max-hit-the-road",
    "rott": "rise-of-the-triad",
    "cosmo": "cosmos-cosmic-adventure",
    "jazz": "jazz-jackrabbit",
    "ball blaster": "3d-ball-blaster",
    "wc1": "wing-commander",
}


def normalize(text: str) -> str:
    """'Command & Conquer' and 'command-and-conquer' both become 'commandandconquer'."""
    return re.sub(r"[^a-z0-9]", "", text.lower().replace("&", "and"))


def _words(text: str) -> str:
    """Lowercase words separated by single spaces, padded so whole-word matching works."""
    return " " + re.sub(r"[^a-z0-9]+", " ", text.lower()).strip() + " "


def known_games() -> list[str]:
    root = Path(config.NOTES_DIR)
    return sorted({p.stem for f in GAME_FOLDERS for p in (root / f).glob("*.md")})


def detect_game(question: str) -> str | None:
    games = set(known_games())
    q_norm = normalize(question)
    q_words = _words(question)

    # 1) file-name matches, e.g. "doom 2" -> doom-2
    hits = [(len(normalize(g)), g) for g in games if normalize(g) in q_norm]

    # 2) alias matches, whole words only so 'mk' can't fire inside 'bookmark'
    for alias, slug in ALIASES.items():
        if slug in games and _words(alias) in q_words:
            hits.append((len(normalize(alias)), slug))

    # Longest match wins: 'simcity 2k' (9) beats 'simcity' (7)
    return max(hits)[1] if hits else None
