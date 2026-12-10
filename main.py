import sys

from graph import build_graph


def main():
    if "--ingest" in sys.argv:
        from rag.ingest import ingest
        print(f"Stored {ingest()} chunks.")
        return

    debug = "--debug" in sys.argv  # shows route, game and retrieved chunks
    app = build_graph()
    print("DOS-BOT online. Type 'exit' to quit.")
    while True:
        q = input("\nC:\\> ").strip()
        if q.lower() in {"exit", "quit"}:
            break
        if not q:
            continue
        result = app.invoke({"question": q})
        if debug:
            print(f"\n[route] {result.get('route')}  [game] {result.get('game')}\n")
            for c in result.get("context", []):
                print(f"[chunk] {c}")
        answer = result["answer"].replace("```text", "").replace("```", "").replace("`", "")
        print("\n" + answer.strip())


if __name__ == "__main__":
    main()
