from typing import Literal
from pydantic import BaseModel

from llm import get_llm
from state import State

ROUTER_PROMPT = """You route messages for a retro MS-DOS and DOS-games helper.
Pick exactly one route:
- "cheats": the user ASKS for cheat codes, console commands, passwords, debug modes, level skips.
- "tips": the user ASKS how to play, strategy, secrets, how to beat a level or boss.
- "system": the user ASKS about DOS commands, CONFIG.SYS/AUTOEXEC.BAT, memory, DOSBox
  settings, sound/speed/compatibility problems.
- "save": the user is GIVING you a note, tip, cheat or fact to remember or store
  (e.g. "remember that...", "add a note...", "I found that..."). Questions are never "save".
- "chat": greetings, small talk, or anything unrelated.

Message: {question}"""


class RouteChoice(BaseModel):
    route: Literal["cheats", "tips", "system", "save", "chat"]


def router_node(state: State) -> State:
    # Deterministic shortcut: "note: ..." always means save (and skips an LLM call).
    if state["question"].lstrip().lower().startswith("note:"):
        return {"route": "save"}
    llm = get_llm().with_structured_output(RouteChoice)
    choice = llm.invoke(ROUTER_PROMPT.format(question=state["question"]))
    return {"route": choice.route}
