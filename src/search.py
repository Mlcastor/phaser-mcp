from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SearchResult:
    id: str
    title: str
    section: str
    url: str
    snippet: str
    relevance_score: float


def search_phaser_docs(
    query: str, *, limit: int = 5, section_filter: str | None = None
) -> list[SearchResult]:
    """Search the Phaser docs index.

    Phase 1: placeholder implementation so the project has a stable API surface.
    Phase 3 will implement hybrid search (BM25 + embeddings).
    """
    if not query or not query.strip():
        raise ValueError("query must be a non-empty string")

    # Stub: no index yet, return empty results.
    _ = section_filter
    return [] if limit > 0 else []
