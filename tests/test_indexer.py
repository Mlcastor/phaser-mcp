from src.indexer import chunk_docs


def test_chunk_docs_creates_chunks() -> None:
    chunks = chunk_docs([("Title", "Some content")])
    assert len(chunks) == 1
    assert chunks[0].title == "Title"
