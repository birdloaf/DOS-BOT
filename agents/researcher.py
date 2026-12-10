from rag.games import detect_game
from rag.retriever import retrieve
from state import State


def researcher_node(state: State) -> State:
    """No LLM here: game detection is string matching, retrieval is vector math."""
    route = state["route"]  # cheats / tips / system
    game = detect_game(state["question"]) if route in ("cheats", "tips") else None
    docs = retrieve(state["question"], note_type=route, game=game)
    return {"context": [d.page_content for d in docs], "game": game}
