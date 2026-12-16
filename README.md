# DOS-BOT (LangGraph + RAG + Gemini)

Setup: venv -> pip install -r requirements.txt -> copy .env.example to .env and add your key.

## Run
python launch.py          # opens DOS-BOT in its own terminal window (Windows)
run.bat                   # same, by double-click
python main.py --debug    # in the current terminal, with route/game/query/chunk details
python main.py --ingest   # force a full index rebuild (normally automatic)

## Notes layout
data/notes/cheats/<game>.md   cheat codes, console commands
data/notes/tips/<game>.md     strategy, secrets, how-to-play
data/notes/system/*.md        DOS commands, DOSBox, config
One note per chunk, separated by a line containing only ---. Edits are indexed automatically.

## Memory
Short-term: the current conversation (follow-ups like "and its tips?" work). /new resets it.
Long-term: facts about you in data/memory/profile.txt. /remember, /memory, /forget.

## MCP
python mcp_server.py       # MCP server over stdio (waits for a client)
python tools/mcp_demo.py   # self-test: lists tools, runs a search
.vscode/mcp.json           # lets VS Code use the server (check your VS Code version's MCP docs)
Tools: search_notes, list_games, save_note
