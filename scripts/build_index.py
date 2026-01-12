from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone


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


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the Phaser MCP docs index artifacts."
    )
    parser.add_argument(
        "--output-dir",
        default="data",
        help="Where to write docs.json and embeddings.npy",
    )
    args = parser.parse_args()

    build_placeholder_index(args.output_dir)
    print(f"Wrote placeholder index to {args.output_dir}/docs.json")


if __name__ == "__main__":
    main()
