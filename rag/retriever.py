"""QUERY PHASE (retrieval half): question -> top-k similar chunks. No LLM involved."""
from langchain_chroma import Chroma
from langchain_core.documents import Document

import config
from llm import get_embeddings

_store = None


def _get_store() -> Chroma:
    global _store
    if _store is None:
        _store = Chroma(
            persist_directory=config.CHROMA_DIR,
            embedding_function=get_embeddings(),
        )
    return _store


def add_documents(docs: list[Document]) -> None:
    """Add chunks to the live store (used by the Scribe, so no re-ingest is needed)."""
    _get_store().add_documents(docs)


def retrieve(
    question: str,
    note_type: str | None = None,
    game: str | None = None,
    k: int = config.TOP_K,
) -> list[Document]:
    conds = []
    if note_type:
        conds.append({"type": note_type})
    if game:
        conds.append({"game": game})
    if len(conds) > 1:
        flt = {"$and": conds}
    elif conds:
        flt = conds[0]
    else:
        flt = None
    return _get_store().similarity_search(question, k=k, filter=flt)
