from langgraph.graph import StateGraph, START, END

from agents.router import router_node
from agents.researcher import researcher_node
from agents.scribe import scribe_node
from agents.writer import writer_node
from state import State


def pick_next(state: State) -> str:
    route = state["route"]
    if route == "chat":
        return "writer"
    if route == "save":
        return "scribe"
    return "researcher"


def build_graph():
    g = StateGraph(State)
    g.add_node("router", router_node)
    g.add_node("researcher", researcher_node)
    g.add_node("writer", writer_node)
    g.add_node("scribe", scribe_node)

    g.add_edge(START, "router")
    g.add_conditional_edges("router", pick_next, ["researcher", "writer", "scribe"])
    g.add_edge("researcher", "writer")
    g.add_edge("writer", END)
    g.add_edge("scribe", END)
    return g.compile()
