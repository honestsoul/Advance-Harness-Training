"""Level 2. These fail until retrieve() runs a vector search (RAG)."""

from trailhead_core import store


def test_retrieve_returns_passages(agent_pkg):
    ids = agent_pkg.retrieval.retrieve("How do I set up my tent?")
    assert len(ids) == agent_pkg.retrieval.TOP_K


def test_search_by_meaning_finds_the_manual(agent_pkg):
    ids = agent_pkg.retrieval.retrieve("How do I clean my rain jacket?")
    assert "manual_ridgeline_shell" in {store.chunk_by_id(i).doc_id for i in ids}


def test_search_docs_hands_passages_to_the_model(agent_pkg):
    result = agent_pkg.retrieval.search_docs("warranty on a sleeping bag")
    assert result["results"] and all(r["text"] for r in result["results"])
