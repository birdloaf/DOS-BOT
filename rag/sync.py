"""Keeps the vector store in step with the note files, so hand edits work without --ingest.

How: a manifest (inside the chroma folder) remembers each note file's modified-time and size,
plus the chunk ids it produced. Before every search, sync_notes() stats the files (fast) and
re-embeds ONLY the files that changed, were added, or were deleted.

Gentle on API limits: embedding happens in small batches, rate-limit errors are retried with
a growing wait, and progress is saved after every batch. If something still fails, what was
done is kept and the next question carries on from there.

The .md files are the source of truth. Deleting data/chroma/ is always safe: the next
question rebuilds everything.
"""
import json
import shutil
import time
from collections import Counter
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document

import config
from llm import get_embeddings
from rag.retriever import _get_store, reset_store

MANIFEST = Path(config.CHROMA_DIR) / "manifest.json"
BATCH_CHUNKS = 15  # chunks per embedding request; small batches stay under API limits
RETRIES = 4        # extra tries on "too many requests", waiting 5s, 10s, 20s, 40s


def make_doc(note_type: str, game: str, piece: str, chunk: int) -> Document:
    return Document(
        # Game name is in the text too, which helps the embedding match.
        page_content=f"{game} ({note_type}): {piece}",
        metadata={"type": note_type, "game": game, "chunk": chunk},
    )


def note_files() -> list[Path]:
    return sorted(Path(config.NOTES_DIR).glob("*/*.md"))


def file_chunks(path: Path) -> tuple[list[Document], list[str]]:
    """One note per chunk, split on a line containing only '---'. TODO stubs are skipped."""
    note_type, game = path.parent.name, path.stem
    docs, ids = [], []
    for i, piece in enumerate(path.read_text(encoding="utf-8").split("\n---\n")):
        piece = piece.strip()
        if not piece or piece.upper().startswith("TODO"):
            continue
        docs.append(make_doc(note_type, game, piece, i))
        ids.append(f"{note_type}/{game}#{i}")
    return docs, ids


def _sig(path: Path) -> list[int]:
    st = path.stat()
    return [st.st_mtime_ns, st.st_size]


def _load_manifest() -> dict | None:
    """None means 'no index yet' (file missing or unreadable)."""
    try:
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _save_manifest(manifest: dict) -> None:
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest), encoding="utf-8")


def _wipe() -> None:
    reset_store()
    shutil.rmtree(config.CHROMA_DIR, ignore_errors=True)
    _save_manifest({})


def _is_rate_limit(e: Exception) -> bool:
    s = str(e).lower()
    return "429" in s or "resource_exhausted" in s or "quota" in s or "rate limit" in s


def _with_retry(fn):
    for attempt in range(RETRIES + 1):
        try:
            return fn()
        except Exception as e:
            if attempt == RETRIES or not _is_rate_limit(e):
                raise
            wait = 5 * 2 ** attempt
            print(f"[sync] API limit hit, waiting {wait}s...")
            time.sleep(wait)


def _apply(manifest: dict) -> int:
    """Bring the store in step with the files, a few files at a time. Returns chunks embedded."""
    current = {str(p): p for p in note_files()}
    gone = [k for k in manifest if k not in current]
    todo = []  # (key, sig, docs, ids) for new or edited files
    for key, path in current.items():
        sig = _sig(path)
        if manifest.get(key, {}).get("sig") != sig:
            docs, ids = file_chunks(path)
            todo.append((key, sig, docs, ids))
    if not gone and not todo:
        return 0

    store = _get_store()
    if gone:
        store.delete(ids=[i for k in gone for i in manifest[k]["ids"]])
        for k in gone:
            manifest.pop(k)
        _save_manifest(manifest)

    total = sum(len(t[2]) for t in todo)
    done, batch = 0, []

    def flush():
        nonlocal done, batch
        stale = [i for k, *_ in batch for i in manifest.get(k, {}).get("ids", [])]
        docs = [d for _, _, ds, _ in batch for d in ds]
        ids = [i for _, _, _, ii in batch for i in ii]
        if stale:
            store.delete(ids=stale)
        if docs:
            _with_retry(lambda: store.add_documents(docs, ids=ids))
        for k, sig, _, ii in batch:
            manifest[k] = {"sig": sig, "ids": ii}
        _save_manifest(manifest)  # progress is kept even if a later batch fails
        done += len(docs)
        batch = []
        if total > BATCH_CHUNKS:
            print(f"[sync] indexed {done}/{total} chunks...")

    pending = 0
    for entry in todo:
        batch.append(entry)
        pending += len(entry[2])
        if pending >= BATCH_CHUNKS:
            flush()
            pending = 0
    if batch:
        flush()

    if total <= BATCH_CHUNKS:
        print(f"[sync] updated {len(todo) + len(gone)} file(s), {total} chunk(s)")
    return total


def rebuild_index() -> int:
    """Wipe and rebuild everything. Used by --ingest."""
    all_chunks = [d for p in note_files() for d in file_chunks(p)[0]]
    if not all_chunks:
        raise ValueError(f"No notes found in {config.NOTES_DIR}/<type>/")
    _wipe()
    _apply({})
    counts = Counter(d.metadata["type"] for d in all_chunks)
    games = {d.metadata["game"] for d in all_chunks if d.metadata["type"] != "system"}
    print(f"By type: {dict(counts)} | games with real notes: {len(games)}")
    return len(all_chunks)


def sync_notes() -> None:
    """Cheap check before each search; does work only when a note file changed."""
    try:
        manifest = _load_manifest()
        if manifest is None:
            print("[sync] building the index from your notes (first run, may take a minute)...")
            _wipe()
            manifest = {}
        _apply(manifest)
    except Exception as e:  # keep the app alive; saved progress is picked up next time
        print(f"[sync] paused: {e}")
        print("[sync] Progress is saved. The rest continues on your next question.")
