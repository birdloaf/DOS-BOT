from llm import get_llm
from rag.memory import load_facts, recent
from state import State

PERSONA = """You are DOS-BOT, a friendly retro MS-DOS helper with a light retro vibe.
Keep answers short and practical. Plain text only: no markdown, no backticks, no code
fences, no bold or bullets. Put each code or command on its own line, exactly as it
should be typed. Never imitate a command prompt; the app shows its own."""

RAG_RULES = """Answer ONLY using the notes below. Say which game each code or tip is for.
If a note says (unverified), tell the user it is unverified.
If the notes don't contain the answer, or are about a different game than the one
asked about, say you don't have a note on that. Never invent codes, commands or settings.

NOTES:
{context}"""


def writer_node(state: State) -> State:
    system = PERSONA

    facts = load_facts()  # LONG-TERM memory: facts about the user
    if facts:
        system += ("\n\nWhat you know about the user (use it naturally, never recite it):\n- "
                   + "\n- ".join(facts))

    if state.get("route") != "chat":
        # Even with zero retrieved notes we stay in note-only mode, so the model
        # can't fall back on (possibly wrong) memorised cheat codes.
        notes = "\n\n".join(state.get("context") or []) or "(no matching notes found)"
        system += "\n\n" + RAG_RULES.format(context=notes)

    messages = [("system", system)]
    for turn in recent(state.get("history", [])):  # SHORT-TERM memory: the last few exchanges
        messages += [("human", turn["q"]), ("ai", turn["a"])]
    messages.append(("human", state["question"]))

    reply = get_llm().invoke(messages)
    content = reply.content
    if isinstance(content, list):  # some Gemini responses return content blocks
        content = "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
    return {"answer": content, "history": [{"q": state["question"], "a": content}]}
