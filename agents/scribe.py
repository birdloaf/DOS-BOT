"""Scribe agent: turns what the user says into short, atomic note DRAFTS.
It does not save anything. main.py asks the user to confirm, then rag/notes.py saves.
"""
import re
from typing import Literal
from pydantic import BaseModel

from llm import get_llm
from rag.games import detect_game
from rag.notes import slugify
from state import State

SCRIBE_PROMPT = """You turn the user's message into short, atomic notes for a retro
MS-DOS games and DOS helper.

RULES:
- Use ONLY facts the user wrote. Never add, correct or guess codes, commands or settings.
- One fact per note. Split a long message into several notes.
- Start each note with the game name. Keep codes and commands exactly as written.
- type "cheats": codes, console commands, passwords, debug modes.
- type "tips": strategy, secrets, how-to-play advice.
- type "system": DOS commands, config files, DOSBox settings (leave game empty).
- unverified = true only if the user sounds unsure ("I think", "maybe", "not sure").
- If there is no usable note, return an empty list.

Message: {text}"""


class Item(BaseModel):
    game: str
    type: Literal["cheats", "tips", "system"]
    note: str
    unverified: bool


class Items(BaseModel):
    items: list[Item]


def scribe_node(state: State) -> State:
    text = re.sub(r"^\s*note:\s*", "", state["question"], flags=re.I)
    result = get_llm().with_structured_output(Items).invoke(SCRIBE_PROMPT.format(text=text))

    drafts, lines = [], []
    for it in result.items:
        note = it.note.strip()
        if not note:
            continue
        if it.type == "system":
            game, is_new = "", False
        else:
            game = detect_game(it.game) or slugify(it.game)  # known game, else a new one
            if not game:
                continue  # cheats/tips need a game name
            is_new = detect_game(it.game) is None
        drafts.append({"type": it.type, "game": game, "note": note,
                       "unverified": it.unverified, "new_game": is_new})
        tag = f"[{it.type}] {game or 'system'}" + (" (NEW GAME FILE)" if is_new else "")
        lines.append(f"{len(drafts)}. {tag}: {note}" + (" (unverified)" if it.unverified else ""))

    if not drafts:
        return {"drafts": [], "answer": "I couldn't find a note in that. Try: note: <game> <what you learned>"}
    return {"drafts": drafts, "answer": "Here's what I'll save:\n" + "\n".join(lines)}
