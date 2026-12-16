"""DOS-BOT notes as an MCP server (stdio), so other AI apps can search and add your notes.

Run it directly:   python mcp_server.py        (it waits for an MCP client; that's normal)
Quick self-test:   python tools/mcp_demo.py
IMPORTANT: stdout is the MCP wire. Anything printed there corrupts the protocol, so the
helper below sends the project's normal print() output to stderr instead.
"""
import contextlib
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)  # config.py uses relative paths; MCP clients start us from anywhere
sys.path.insert(0, str(ROOT))

from mcp.server.fastmcp import FastMCP  # noqa: E402

from rag.games import detect_game, known_games  # noqa: E402
from rag.notes import save_drafts, slugify  # noqa: E402
from rag.retriever import retrieve  # noqa: E402
from rag.sync import sync_notes  # noqa: E402

mcp = FastMCP("dos-bot")
KINDS = ("cheats", "tips", "system")


def _quiet(fn, *args, **kwargs):
    with contextlib.redirect_stdout(sys.stderr):
        return fn(*args, **kwargs)


@mcp.tool()
def search_notes(query: str, kind: str = "", game: str = "") -> str:
    """Search the MS-DOS games notes. kind is optional: 'cheats', 'tips' or 'system'.
    game is optional: a note file name like 'doom-2'; if empty it is guessed from the query."""
    _quiet(sync_notes)
    note_type = kind if kind in KINDS else None
    if not game and note_type != "system":
        game = detect_game(query) or ""
    docs = _quiet(retrieve, query, note_type=note_type, game=game or None)
    return "\n\n".join(d.page_content for d in docs) or "No matching notes."


@mcp.tool()
def list_games() -> str:
    """List every game that has a notes file (cheats and/or tips)."""
    return ", ".join(known_games()) or "No games yet."


@mcp.tool()
def save_note(game: str, kind: str, note: str, unverified: bool = False) -> str:
    """Save one note. kind is 'cheats', 'tips' or 'system' (leave game empty for system).
    The note is written to the notes folder and searchable on the next search."""
    if kind not in KINDS:
        return "kind must be 'cheats', 'tips' or 'system'."
    slug = "" if kind == "system" else (detect_game(game) or slugify(game))
    if kind != "system" and not slug:
        return "Please give a game name."
    return _quiet(save_drafts, [{"type": kind, "game": slug, "note": note, "unverified": unverified}])


if __name__ == "__main__":
    mcp.run()  # stdio transport by default
