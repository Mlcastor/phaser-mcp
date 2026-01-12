# `data/`

This directory stores **generated indexing artifacts** used by the MCP server at runtime.

Expected files (created by `scripts/build_index.py`):

- `docs.json`: Parsed + chunked Phaser documentation with metadata.
- `embeddings.npy`: Precomputed embedding matrix for semantic search.
- Other helper files like mappings or BM25 stats (as needed).

Notes:

- The contents of this folder may be **large**.
- Keep the index format **deterministic** so builds are reproducible.


