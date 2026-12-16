import operator
from typing import Annotated, TypedDict


class State(TypedDict, total=False):
    question: str
    query: str          # standalone version of the question (follow-ups resolved from history)
    route: str          # "cheats", "tips", "system", "save" or "chat"
    game: str | None    # detected game (file-name slug), if any
    context: list[str]  # retrieved chunks
    drafts: list[dict]  # notes the Scribe proposes to save (waiting for confirmation)
    answer: str
    # SHORT-TERM MEMORY: the conversation so far. The reducer (operator.add) appends new
    # exchanges instead of overwriting, and LangGraph's checkpointer keeps it per thread.
    history: Annotated[list[dict], operator.add]
