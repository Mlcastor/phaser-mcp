from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# Ensure repo root is importable when executing this file directly:
# `python scripts/build_index.py ...`
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.indexer import (
    DEFAULT_EMBEDDING_MODEL,
    build_chunks_from_repo,
    clone_phaser_docs_repo,
    write_docs_json,
)


def build_placeholder_index(output_dir: str) -> None:
    """Phase 1 scaffold: write minimal placeholder artifacts.

    Phase 2 will replace this with real docs fetching + parsing + embedding build.
    """
    os.makedirs(output_dir, exist_ok=True)

    docs_path = os.path.join(output_dir, "docs.json")
    payload = {
        "version": "unknown",
        "phaser_commit": "unknown",
        "built_at": datetime.now(timezone.utc).isoformat(),
        "total_chunks": 0,
        "chunks": [],
    }
    with open(docs_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")


def build_index(
    *,
    output_dir: str,
    repo_url: str,
    ref: str | None,
    with_embeddings: bool,
    embedding_model: str,
) -> None:
    repo_dir, commit_sha = clone_phaser_docs_repo(repo_url, ref=ref)
    try:
        chunks = build_chunks_from_repo(repo_dir, commit_sha=commit_sha)

        out_dir = os.path.abspath(output_dir)
        os.makedirs(out_dir, exist_ok=True)

        docs_json_path = os.path.join(out_dir, "docs.json")
        mapping_path = os.path.join(out_dir, "chunk_to_embedding_idx.json")
        mapping = {c.id: idx for idx, c in enumerate(chunks)}
        with open(mapping_path, "w", encoding="utf-8") as f:
            json.dump(mapping, f, indent=2)
            f.write("\n")

        write_docs_json(
            chunks,
            output_path=Path(docs_json_path),
            phaser_commit=commit_sha,
            embedding_model=embedding_model if with_embeddings else None,
        )

        if not with_embeddings:
            print("Skipping embeddings generation (--no-embeddings).")
            return

        # Lazy import: avoids pulling torch/transformers into simple CI paths.
        from sentence_transformers import SentenceTransformer
        import numpy as np

        model = SentenceTransformer(embedding_model)
        texts = [c.full_text for c in chunks]
        embeddings = model.encode(
            texts,
            batch_size=32,
            show_progress_bar=True,
            normalize_embeddings=True,
        )

        embeddings_path = os.path.join(out_dir, "embeddings.npy")
        np.save(embeddings_path, np.asarray(embeddings))

        # Update docs.json embedding_idx fields deterministically.
        with open(docs_json_path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        for i, ch in enumerate(payload.get("chunks", [])):
            ch["embedding_idx"] = i
        payload["embedding_model"] = embedding_model
        with open(docs_json_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
            f.write("\n")
    finally:
        # Cleanup temp clone directory.
        try:
            import shutil

            shutil.rmtree(repo_dir, ignore_errors=True)
        except OSError:
            pass


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the Phaser MCP docs index artifacts."
    )
    parser.add_argument(
        "--output-dir",
        default="data",
        help="Where to write docs.json and embeddings.npy",
    )
    parser.add_argument(
        "--repo-url",
        default="https://github.com/photonstorm/phaser3-docs.git",
        help="Git repo URL for Phaser docs source.",
    )
    parser.add_argument(
        "--ref",
        default=None,
        help="Optional git ref (commit/tag/branch) to build from.",
    )
    parser.add_argument(
        "--no-embeddings",
        action="store_true",
        help="Skip embeddings generation (useful for CI).",
    )
    parser.add_argument(
        "--embedding-model",
        default=DEFAULT_EMBEDDING_MODEL,
        help="SentenceTransformers model name for query/document embeddings.",
    )
    args = parser.parse_args()

    # Phase 2: real build
    build_index(
        output_dir=args.output_dir,
        repo_url=args.repo_url,
        ref=args.ref,
        with_embeddings=not args.no_embeddings,
        embedding_model=args.embedding_model,
    )
    print(f"Index build complete in {args.output_dir}/")


if __name__ == "__main__":
    main()
