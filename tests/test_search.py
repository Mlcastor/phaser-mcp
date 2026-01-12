import pytest

from src.search import search_phaser_docs


def test_search_rejects_empty_query() -> None:
    with pytest.raises(ValueError):
        search_phaser_docs("")


def test_search_returns_list_for_valid_query() -> None:
    results = search_phaser_docs("sprite", limit=5)
    assert isinstance(results, list)
