"""INGEST PHASE: load -> chunk -> embed -> store. Re-run whenever notes change.

Folder layout decides the metadata:
  data/notes/cheats/doom.md   -> type='cheats', game='doom'
  data/notes/tips/doom.md     -> type='tips',   game='doom'
  data/notes/system/*.md      -> type='system'  (DOS commands, DOSBox, config)
One note per chunk, separated by a line containing only '---'.
Chunks starting with TODO are skipped, so empty stubs cost nothing.
"""
import shutil
from collections import Counter
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document

import config
from llm import get_embeddings


def make_doc(note_type: str, game: str, piece: str, chunk: int) -> Document:
    """The one place that decides how a note becomes a stored chunk (also used by the Scribe)."""
    return Document(
        # Game name is in the text too, which helps the embedding match.
        page_content=f"{game} ({note_type}): {piece}",
        metadata={"type": note_type, "game": game, "chunk": chunk},
    )


def load_chunks() -> list[Document]:
    chunks = []
    for path in sorted(Path(config.NOTES_DIR).glob("*/*.md")):
        note_type = path.parent.name
        game = path.stem
        text = path.read_text(encoding="utf-8")
        for i, piece in enumerate(text.split("\n---\n")):
            piece = piece.strip()
            if not piece or piece.upper().startswith("TODO"):
                continue
            chunks.append(make_doc(note_type, game, piece, i))
    return chunks


def ingest() -> int:
    chunks = load_chunks()
    if not chunks:
        raise SystemExit(f"No notes found in {config.NOTES_DIR}/<type>/")
    shutil.rmtree(config.CHROMA_DIR, ignore_errors=True)  # rebuild from scratch
    Chroma.from_documents(
        chunks,
        embedding=get_embeddings(),
        persist_directory=config.CHROMA_DIR,
    )
    counts = Counter(c.metadata["type"] for c in chunks)
    games = {c.metadata["game"] for c in chunks if c.metadata["type"] != "system"}
    print(f"By type: {dict(counts)} | games with real notes: {len(games)}")
    return len(chunks)


if __name__ == "__main__":
    print(f"Stored {ingest()} chunks.")
