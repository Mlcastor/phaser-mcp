# Contributing

Thanks for considering a contribution to **phaser-mcp**!

## Development setup

Requirements:

- Python 3.11+

Install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
```

Optional (only needed to generate `embeddings.npy` during indexing):

```bash
pip install -r requirements-embeddings.txt
```

Run tests:

```bash
pytest
```

## Project layout

- `src/`: Python source for the MCP server and indexing/search code.
- `scripts/`: One-off scripts (e.g. building the docs index).
- `data/`: Generated index artifacts (docs chunks, embeddings, etc).
- `tests/`: Pytest tests.

## Style

- Use **type hints** and keep functions small.
- Prefer **pure functions** for search/indexing logic.
- Add docstrings for non-trivial logic.

## Submitting changes

- Create a branch from `main`
- Keep PRs focused and small
- Ensure CI is green


