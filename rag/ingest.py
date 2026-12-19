"""Full rebuild of the index:  python main.py --ingest

You rarely need this now: sync_notes() (rag/sync.py) re-indexes edited files automatically
before each search. Use --ingest to force a clean rebuild (e.g. after changing EMBED_MODEL).
"""
from rag.sync import rebuild_index


def ingest() -> int:
    try:
        return rebuild_index()
    except ValueError as e:
        raise SystemExit(str(e))
    except Exception as e:
        raise SystemExit(
            f"Stopped: {e}\nProgress is saved. Start the app and the rest finishes automatically."
        )


if __name__ == "__main__":
    print(f"Stored {ingest()} chunks.")
