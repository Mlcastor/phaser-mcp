from __future__ import annotations

from src.search import search_phaser_docs
from src.utils import get_logger

logger = get_logger(__name__)


def handle_search_tool(
    query: str, limit: int = 5, section_filter: str | None = None
) -> list[dict]:
    """Tool handler (transport + MCP wiring comes in Phase 4)."""
    results = search_phaser_docs(query, limit=limit, section_filter=section_filter)
    return [
        {
            "id": r.id,
            "title": r.title,
            "section": r.section,
            "url": r.url,
            "snippet": r.snippet,
            "relevance_score": r.relevance_score,
        }
        for r in results
    ]


def main() -> None:
    # Phase 1: This is just a placeholder entrypoint so Docker/CI have something stable to call.
    logger.info("phaser-mcp server scaffold is set up (Phase 1).")
    logger.info(
        "Next step: implement MCP stdio transport + tool registration (Phase 4)."
    )


if __name__ == "__main__":
    main()
