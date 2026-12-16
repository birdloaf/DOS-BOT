"""Keeps the vector store in step with the note files, so hand edits work without --ingest.

How: a manifest (inside the chroma folder) remembers each note file's modified-time and size,
plus the chunk ids it produced. Before every search, sync_notes() stats the files (fast) and
re-embeds ONLY the files that changed, were added, or were deleted.

The .md files are the source of truth. Deleting data/chroma/ is always safe: the next
question rebuilds everything.
"""
import json
import shutil
from collections import Counter
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document

import config
from llm import get_embeddings
from rag.retriever import _get_store, reset_store

MANIFEST = Path(config.CHROMA_DIR) / "manifest.json"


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


def _load_manifest() -> dict:
    try:
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _save_manifest(manifest: dict) -> None:
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest), encoding="utf-8")


def rebuild_index() -> int:
    """Wipe and rebuild everything. Used by --ingest and when no manifest exists yet."""
    docs, ids, manifest = [], [], {}
    for p in note_files():
        d, i = file_chunks(p)
        docs += d
        ids += i
        manifest[str(p)] = {"sig": _sig(p), "ids": i}
    if not docs:
        raise ValueError(f"No notes found in {config.NOTES_DIR}/<type>/")

    reset_store()
    shutil.rmtree(config.CHROMA_DIR, ignore_errors=True)
    Chroma.from_documents(
        docs, embedding=get_embeddings(), persist_directory=config.CHROMA_DIR, ids=ids
    )
    _save_manifest(manifest)  # only after a successful build, so a failure retries next time

    counts = Counter(d.metadata["type"] for d in docs)
    games = {d.metadata["game"] for d in docs if d.metadata["type"] != "system"}
    print(f"By type: {dict(counts)} | games with real notes: {len(games)}")
    return len(docs)


def sync_notes() -> None:
    """Cheap check before each search; does work only when a note file changed."""
    manifest = _load_manifest()
    if not manifest:
        print("[sync] building the index from your notes...")
        try:
            print(f"[sync] indexed {rebuild_index()} chunks")
        except Exception as e:  # e.g. rate limit: just retry on the next question
            print(f"[sync] failed, will retry next question: {e}")
        return

    current = {str(p): p for p in note_files()}
    new_manifest = dict(manifest)
    stale_ids, new_docs, new_ids = [], [], []
    changed = 0

    for key, entry in manifest.items():  # files that were deleted
        if key not in current:
            stale_ids += entry["ids"]
            new_manifest.pop(key)
            changed += 1

    for key, path in current.items():  # files that are new or edited
        sig = _sig(path)
        old = manifest.get(key)
        if old and old["sig"] == sig:
            continue
        docs, ids = file_chunks(path)
        stale_ids += old["ids"] if old else []
        new_docs += docs
        new_ids += ids
        new_manifest[key] = {"sig": sig, "ids": ids}
        changed += 1

    if not changed:
        return
    try:
        store = _get_store()
        if stale_ids:
            store.delete(ids=stale_ids)
        if new_docs:
            store.add_documents(new_docs, ids=new_ids)
    except Exception as e:  # manifest untouched, so the next question retries
        print(f"[sync] failed, will retry next question: {e}")
        return
    _save_manifest(new_manifest)
    print(f"[sync] updated {changed} file(s), {len(new_docs)} chunk(s)")
