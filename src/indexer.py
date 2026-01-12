from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class DocChunk:
    id: str
    title: str
    section: str
    url: str
    snippet: str
    full_text: str
    tags: list[str]
    difficulty: str
    embedding_idx: int | None = None


def chunk_docs(raw_pages: Iterable[tuple[str, str]]) -> list[DocChunk]:
    """Convert raw documentation pages into semantic chunks.

    Phase 1: stub implementation. Phase 2 will implement real parsing + chunking.
    """
    chunks: list[DocChunk] = []
    for idx, (title, text) in enumerate(raw_pages):
        snippet = (text or "").strip().replace("\n", " ")[:150]
        chunks.append(
            DocChunk(
                id=f"page-{idx}",
                title=title or f"Page {idx}",
                section="",
                url="",
                snippet=snippet,
                full_text=text or "",
                tags=[],
                difficulty="beginner",
                embedding_idx=None,
            )
        )
    return chunks
