from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Iterator

from bs4 import BeautifulSoup

DEFAULT_PHASER_DOCS_REPO_URL = "https://github.com/photonstorm/phaser3-docs.git"
DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

MIN_WORDS_PER_CHUNK = 200
MAX_WORDS_PER_CHUNK = 1500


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


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", (text or "").strip().lower()).strip("-")
    return slug or "chunk"


def _tokenize_tags(text: str) -> list[str]:
    # Heuristic tags: CamelCase identifiers and dotted API-like tokens
    tags = set(re.findall(r"\b[A-Z][A-Za-z0-9_]+\b", text))
    tags |= set(re.findall(r"\b[a-zA-Z_]+(?:\.[a-zA-Z0-9_]+)+\b", text))
    # keep small and deterministic
    return sorted(t for t in tags if 2 <= len(t) <= 64)[:40]


def _strip_markdown(md: str) -> str:
    text = md or ""
    # Remove fenced code markers but keep content
    text = re.sub(r"```[^\n]*\n", "", text)
    text = text.replace("```", "")
    # Remove images: ![alt](url) -> alt
    text = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", text)
    # Links: [text](url) -> text
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    # Inline HTML tags
    text = re.sub(r"<[^>]+>", " ", text)
    # Collapse whitespace
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _read_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def _extract_title_from_markdown(md: str, fallback: str) -> str:
    for line in (md or "").splitlines():
        if line.startswith("# "):
            return line[2:].strip() or fallback
    return fallback


def _split_markdown_by_h2(md: str) -> list[tuple[str, str]]:
    """Return list of (section_title, section_text) split by H2 headings."""
    lines = (md or "").splitlines()
    sections: list[tuple[str, list[str]]] = []
    current_title = ""
    current_lines: list[str] = []

    def flush() -> None:
        nonlocal current_lines
        if current_lines:
            sections.append((current_title, current_lines))
            current_lines = []

    for line in lines:
        if line.startswith("## "):
            flush()
            current_title = line[3:].strip()
            continue
        current_lines.append(line)
    flush()

    if not sections:
        return [("", md)]

    return [(title, "\n".join(body).strip()) for title, body in sections]


def _word_count(text: str) -> int:
    return len(re.findall(r"\S+", text or ""))


def _split_text_by_word_limits(
    text: str, *, min_words: int, max_words: int
) -> list[str]:
    """Split text into chunks <= max_words, trying to respect paragraph boundaries."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text or "") if p.strip()]
    if not paragraphs:
        return []

    chunks: list[str] = []
    buf: list[str] = []
    buf_words = 0

    def flush() -> None:
        nonlocal buf, buf_words
        if buf:
            chunks.append("\n\n".join(buf).strip())
            buf = []
            buf_words = 0

    for para in paragraphs:
        w = _word_count(para)
        if buf and (buf_words + w) > max_words:
            flush()
        buf.append(para)
        buf_words += w

        if buf_words >= max_words:
            flush()

    flush()

    # Merge tiny tail chunks forward/backward to satisfy min_words where feasible.
    if len(chunks) <= 1:
        return chunks

    merged: list[str] = []
    i = 0
    while i < len(chunks):
        cur = chunks[i]
        if _word_count(cur) >= min_words or i == len(chunks) - 1:
            merged.append(cur)
            i += 1
            continue

        # Try merge with next
        nxt = chunks[i + 1]
        combined = f"{cur}\n\n{nxt}".strip()
        if _word_count(combined) <= max_words:
            merged.append(combined)
            i += 2
            continue

        # Otherwise keep as-is (better than dropping content)
        merged.append(cur)
        i += 1

    return merged


def clone_phaser_docs_repo(
    repo_url: str = DEFAULT_PHASER_DOCS_REPO_URL, *, ref: str | None = None
) -> tuple[Path, str]:
    """Clone the Phaser docs repository into a temp directory and return (path, commit_sha)."""
    tmpdir = Path(tempfile.mkdtemp(prefix="phaser3-docs-"))
    clone_cmd = ["git", "clone", "--depth", "1", repo_url, str(tmpdir)]
    subprocess.run(
        clone_cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )

    if ref:
        subprocess.run(
            ["git", "checkout", ref],
            check=True,
            cwd=str(tmpdir),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    rev = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        check=True,
        cwd=str(tmpdir),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    ).stdout.strip()
    return tmpdir, rev


def iter_doc_files(repo_dir: Path) -> Iterator[Path]:
    """Yield documentation-like source files from the repo."""
    for root, dirs, files in os.walk(repo_dir):
        # skip large / irrelevant dirs
        dirs[:] = [
            d for d in dirs if d not in {".git", "node_modules", "dist", "build"}
        ]
        for fname in files:
            p = Path(root) / fname
            if p.suffix.lower() in {".md", ".markdown", ".html", ".htm"}:
                yield p


def _github_blob_url(commit_sha: str, relpath: str) -> str:
    rel = relpath.replace(os.sep, "/")
    return f"https://github.com/photonstorm/phaser3-docs/blob/{commit_sha}/{rel}"


def _parse_file_to_text(path: Path) -> tuple[str, str]:
    raw = _read_text_file(path)
    if path.suffix.lower() in {".html", ".htm"}:
        soup = BeautifulSoup(raw, "lxml")
        title = (
            soup.title.string.strip() if soup.title and soup.title.string else path.stem
        )
        return title, soup.get_text(separator="\n", strip=True)

    title = _extract_title_from_markdown(raw, fallback=path.stem)
    return title, _strip_markdown(raw)


def build_chunks_from_repo(repo_dir: Path, *, commit_sha: str) -> list[DocChunk]:
    chunks: list[DocChunk] = []

    for path in iter_doc_files(repo_dir):
        relpath = str(path.relative_to(repo_dir))
        page_title, page_text = _parse_file_to_text(path)
        if not page_text:
            continue

        section_base = " > ".join(Path(relpath).parts[:-1])
        url = _github_blob_url(commit_sha, relpath)
        tags = _tokenize_tags(page_text)

        if path.suffix.lower() in {".md", ".markdown"}:
            raw = _read_text_file(path)
            parts = _split_markdown_by_h2(raw)
            # If no H2s, fall back to whole page.
            if not parts:
                parts = [("", raw)]

            for idx, (h2_title, md_body) in enumerate(parts):
                cleaned = _strip_markdown(md_body)
                if not cleaned:
                    continue

                # Respect word limits.
                for jdx, subtext in enumerate(
                    _split_text_by_word_limits(
                        cleaned,
                        min_words=MIN_WORDS_PER_CHUNK,
                        max_words=MAX_WORDS_PER_CHUNK,
                    )
                ):
                    title = h2_title or page_title
                    section = " > ".join(
                        filter(None, [section_base, page_title, h2_title])
                    )
                    chunk_id = _slugify(f"{relpath}::{title}::{idx}::{jdx}")
                    snippet = subtext.replace("\n", " ").strip()[:150]
                    chunks.append(
                        DocChunk(
                            id=chunk_id,
                            title=title,
                            section=section,
                            url=url,
                            snippet=snippet,
                            full_text=subtext,
                            tags=tags,
                            difficulty="intermediate",
                            embedding_idx=None,
                        )
                    )
        else:
            # HTML: chunk by size only
            for jdx, subtext in enumerate(
                _split_text_by_word_limits(
                    page_text,
                    min_words=MIN_WORDS_PER_CHUNK,
                    max_words=MAX_WORDS_PER_CHUNK,
                )
            ):
                chunk_id = _slugify(f"{relpath}::{page_title}::{jdx}")
                snippet = subtext.replace("\n", " ").strip()[:150]
                chunks.append(
                    DocChunk(
                        id=chunk_id,
                        title=page_title,
                        section=" > ".join(filter(None, [section_base, page_title])),
                        url=url,
                        snippet=snippet,
                        full_text=subtext,
                        tags=tags,
                        difficulty="intermediate",
                        embedding_idx=None,
                    )
                )

    return chunks


def write_docs_json(
    chunks: Iterable[DocChunk],
    *,
    output_path: Path,
    phaser_commit: str,
    phaser_version: str = "unknown",
    embedding_model: str | None = None,
) -> dict:
    chunk_list = [asdict(c) for c in chunks]
    payload = {
        "version": phaser_version,
        "phaser_commit": phaser_commit,
        "built_at": datetime.now(timezone.utc).isoformat(),
        "total_chunks": len(chunk_list),
        "chunks": chunk_list,
    }
    if embedding_model:
        payload["embedding_model"] = embedding_model
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload
