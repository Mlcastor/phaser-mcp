from pathlib import Path

from src.indexer import build_chunks_from_repo, write_docs_json


def test_build_chunks_from_repo_parses_markdown(tmp_path: Path) -> None:
    # Create a tiny fake docs tree (no network / no git required).
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir()
    md = docs_dir / "sprites.md"
    md.write_text(
        "# Sprites\n\n"
        "Sprites are game objects.\n\n"
        "## Creating\n\n" + ("word " * 220) + "\n\n"
        "## Animations\n\n" + ("word " * 220),
        encoding="utf-8",
    )

    chunks = build_chunks_from_repo(tmp_path, commit_sha="deadbeef")
    assert len(chunks) >= 2
    assert all(c.full_text for c in chunks)


def test_write_docs_json_writes_valid_payload(tmp_path: Path) -> None:
    output_path = tmp_path / "docs.json"
    payload = write_docs_json([], output_path=output_path, phaser_commit="deadbeef")
    assert payload["phaser_commit"] == "deadbeef"
    assert output_path.exists()
