from typing import TypedDict


class State(TypedDict, total=False):
    question: str
    route: str          # "cheats", "tips", "system", "save" or "chat"
    game: str | None    # detected game (file-name slug), if any
    context: list[str]  # retrieved chunks
    drafts: list[dict]  # notes the Scribe proposes to save (waiting for confirmation)
    answer: str
