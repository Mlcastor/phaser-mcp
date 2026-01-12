# phaser-mcp

An MCP server that exposes **Phaser 3** official documentation to AI agents via a single searchable tool.

## Status

This repo currently contains **Phase 1 (project scaffolding)**:

- Repo structure (`src/`, `scripts/`, `tests/`, `data/`, `.github/`, `docker/`)
- CI workflows (tests + scheduled index build job)

## Local development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

## Build (placeholder) index

Phase 1 includes a placeholder index builder (Phase 2 will implement real indexing):

```bash
python scripts/build_index.py --output-dir data
```

## License

MIT. See `LICENSE`.
