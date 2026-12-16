from rag.games import detect_game
from rag.retriever import retrieve
from rag.sync import sync_notes
from state import State


def researcher_node(state: State) -> State:
    """No LLM here: game detection is string matching, retrieval is vector math."""
    sync_notes()  # picks up notes you edited by hand, before searching
    route = state["route"]  # cheats / tips / system
    query = state.get("query") or state["question"]  # follow-ups already rewritten by the Router
    game = detect_game(query) if route in ("cheats", "tips") else None
    docs = retrieve(query, note_type=route, game=game)
    return {"context": [d.page_content for d in docs], "game": game}
