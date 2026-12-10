# DOS-BOT (LangGraph + RAG + Gemini)

Setup: venv -> pip install -r requirements.txt -> copy .env.example to .env and add your key.

## Notes layout
data/notes/cheats/<game>.md   cheat codes, console commands
data/notes/tips/<game>.md     strategy, secrets, how-to-play
data/notes/system/*.md        DOS commands, DOSBox, config
One note per chunk, separated by a line containing only ---
File name = game slug (doom.md, doom-2.md). Chunks starting with TODO are skipped.

## Workflow
python tools/make_stubs.py   # once: creates empty files for every game in tools/games.txt
python main.py --ingest      # after any note change (prints progress by type)
python main.py --debug       # chat; shows route, detected game, retrieved chunks
