# phaser-mcp

An MCP server that exposes **Phaser 3** official documentation to AI agents via a single searchable tool.

## Status

### Project Paused

This project has beeen paused, due to Phaser's official documentation Terms of Service restrictions.
Waiting for Phaser's answer to our request to be able to use their documentation.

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

Phase 2 includes a real index builder (with an option to skip embeddings):

```bash
python scripts/build_index.py --output-dir data --no-embeddings
```

To generate embeddings, install the optional dependencies:

```bash
pip install -r requirements-embeddings.txt
python scripts/build_index.py --output-dir data
```

## License

MIT. See `LICENSE`.
