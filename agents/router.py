from typing import Literal
from pydantic import BaseModel

from llm import get_llm
from rag.memory import format_history
from state import State

ROUTER_PROMPT = """You route messages for a retro MS-DOS and DOS-games helper.
Pick exactly one route:
- "cheats": the user ASKS for cheat codes, console commands, passwords, debug modes, level skips.
- "tips": the user ASKS how to play, strategy, secrets, how to beat a level or boss.
- "system": the user ASKS about DOS commands, CONFIG.SYS/AUTOEXEC.BAT, memory, DOSBox
  settings, sound/speed/compatibility problems.
- "catalog": the user asks WHICH games or topics you have notes, tips or cheats for
  (e.g. "which games do you have tips on?", "list your games", "what's covered?").
- "save": the user is GIVING you a note, tip, cheat or fact to remember or store
  (e.g. "remember that...", "add a note...", "I found that..."). Questions are never "save".
- "chat": greetings, small talk, or anything unrelated.

Also write "query": if the message is a follow-up that depends on the earlier conversation
(e.g. "what about its cheats?", "and the second one?"), rewrite it as a complete standalone
question that names the game. Otherwise copy the message unchanged.

Earlier conversation:
{history}

Message: {question}"""


class RouteChoice(BaseModel):
    route: Literal["cheats", "tips", "system", "catalog", "save", "chat"]
    query: str


def router_node(state: State) -> State:
    # Deterministic shortcut: "note: ..." always means save (and skips an LLM call).
    if state["question"].lstrip().lower().startswith("note:"):
        return {"route": "save", "query": state["question"]}
    llm = get_llm().with_structured_output(RouteChoice)
    choice = llm.invoke(
        ROUTER_PROMPT.format(
            question=state["question"],
            history=format_history(state.get("history", [])),
        )
    )
    return {"route": choice.route, "query": choice.query.strip() or state["question"]}
