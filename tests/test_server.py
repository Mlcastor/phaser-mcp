from src.server import handle_search_tool


def test_handle_search_tool_returns_json_serializable_list() -> None:
    # With the Phase 1 stub search this is empty but should still be a list of dicts.
    results = handle_search_tool("sprite", limit=5)
    assert isinstance(results, list)
