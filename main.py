import os
import re
import sys
import time
import traceback

from graph import build_graph
from rag import memory

GREEN, RED, DIM, RESET = "\033[92m", "\033[91m", "\033[2m", "\033[0m"

BANNER = f"""{GREEN}+------------------------------------------+
|   DOS-BOT  -  retro MS-DOS helper        |
|   cheats | tips | DOS fixes | your notes |
|   type /help for commands                |
+------------------------------------------+{RESET}"""

HELP = """Commands:
  /help              show this list
  /cls               clear the screen
  /new               start a fresh conversation (clears short-term memory)
  /memory            list what I remember about you (long-term memory)
  /remember <fact>   remember something about you, e.g. /remember I use DOSBox Staging
  /forget <n>        forget fact number n from /memory
  /exit              quit

Save a game note:  note: Doom: F6 quicksaves        (you confirm before it is saved)
Try:               doom cheats   |   and its tips?   |   how do I free conventional memory?"""


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def show_banner():
    clear()
    print(BANNER)


def handle_command(line: str) -> str | None:
    """Returns 'exit', 'new', or None. Prints its own output."""
    cmd, _, arg = line.partition(" ")
    cmd = cmd.lower()
    if cmd in ("/exit", "/quit"):
        return "exit"
    if cmd == "/help":
        print("\n" + HELP)
    elif cmd == "/cls":
        show_banner()
    elif cmd == "/new":
        return "new"
    elif cmd == "/memory":
        facts = memory.load_facts()
        print("\n" + ("\n".join(f"{i}. {f}" for i, f in enumerate(facts, 1)) if facts
                      else "I don't remember anything about you yet. Try /remember <fact>"))
    elif cmd == "/remember":
        print("\n" + memory.add_fact(arg))
    elif cmd == "/forget":
        print("\n" + memory.forget_fact(arg.strip()))
    else:
        print("\nUnknown command. Type /help")
    return None


def main():
    if "--ingest" in sys.argv:
        from rag.ingest import ingest
        print(f"Stored {ingest()} chunks.")
        return

    debug = "--debug" in sys.argv  # shows route, game, timings and retrieved chunks
    os.system("")  # switches on colour codes in the Windows console
    if os.name == "nt":
        os.system("title DOS-BOT")

    app = build_graph()
    session = 1  # each session number is a LangGraph thread = one short-term memory
    show_banner()

    while True:
        try:
            q = input(f"\n{GREEN}C:\\>{RESET} ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not q:
            continue

        if q.startswith("/"):
            action = handle_command(q)
            if action == "exit":
                break
            if action == "new":
                session += 1
                show_banner()
                print(f"\n{DIM}New conversation started.{RESET}")
            continue

        cfg = {"configurable": {"thread_id": f"session-{session}"}}
        inputs = {"question": q, "context": [], "drafts": [], "game": None}  # reset per-turn fields
        result = {}
        try:
            if not debug:
                print(f"{DIM}thinking...{RESET}", end="\r", flush=True)
            last = time.time()
            for step in app.stream(inputs, cfg, stream_mode="updates"):
                for node, update in step.items():
                    if debug:
                        print(f"{DIM}[{node}] {time.time() - last:.1f}s{RESET}")
                    result.update(update or {})
                last = time.time()
            print("\033[K", end="")  # erase the 'thinking...' line
        except Exception as e:  # e.g. rate limit: keep the app alive
            print(f"\033[K\n{RED}[error]{RESET} {e}")
            continue

        if result.get("drafts"):  # the Scribe proposed notes: ask before saving
            print("\n" + result["answer"])
            if input("\nSave these? (y/n) ").strip().lower() in {"y", "yes"}:
                from rag.notes import save_drafts
                print("\n" + save_drafts(result["drafts"]))
            else:
                print("\nDiscarded.")
            continue

        if debug:
            print(f"\n{DIM}[route] {result.get('route')}  [game] {result.get('game')}  "
                  f"[query] {result.get('query')}{RESET}")
            for c in result.get("context", []):
                print(f"{DIM}[chunk] {c}{RESET}\n")
        answer = result["answer"].replace("```text", "").replace("```", "").replace("`", "")
        answer = re.sub(r"(?i)(\s*C:\\>\s*)+$", "", answer.strip())  # drop a stray trailing prompt
        print("\n" + answer)

    print(f"\n{DIM}Bye.{RESET}")


if __name__ == "__main__":
    try:
        main()
    except Exception:  # keep a launched window open long enough to read the error
        traceback.print_exc()
        input("\nPress Enter to close...")
