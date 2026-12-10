from llm import get_llm
from state import State

PERSONA = """You are DOS-BOT, a friendly retro terminal assistant with a light
C:\\> prompt vibe. Keep answers short and practical. Plain text only: no markdown,
no backticks, no code fences, no bold or bullets. Put each code or command on its
own line, exactly as it should be typed."""

RAG_RULES = """Answer ONLY using the notes below. Say which game each code or tip is for.
If the notes don't contain the answer, or are about a different game than the one
asked about, say you don't have a note on that. Never invent codes, commands or settings.

NOTES:
{context}"""


def writer_node(state: State) -> State:
    system = PERSONA
    if state.get("route") != "chat":
        # Even with zero retrieved notes we stay in note-only mode, so the model
        # can't fall back on (possibly wrong) memorised cheat codes.
        notes = "\n\n".join(state.get("context") or []) or "(no matching notes found)"
        system += "\n\n" + RAG_RULES.format(context=notes)
    # TODO: add a mood/state field here to change tone (BMO-style).
    reply = get_llm().invoke([("system", system), ("human", state["question"])])
    content = reply.content
    if isinstance(content, list):  # some Gemini responses return content blocks
        content = "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
    return {"answer": content}
