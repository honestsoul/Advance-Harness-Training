"""Level 3. These fail until retrieval is hybrid: keywords, fusion, filters and rerank."""

from trailhead_core import store


def top_doc(pkg, query, **kw):
    return store.chunk_by_id(pkg.retrieval.retrieve(query, **kw)[0]).doc_id


def test_exact_sku_finds_the_right_tent(agent_pkg):
    assert top_doc(agent_pkg, "What size repair sleeve comes with the TH4471 tent?") == "manual_summit_2p"


def test_superseded_policy_never_returned(agent_pkg):
    ids = agent_pkg.retrieval.retrieve("How many days do I have to return something?")
    assert all(store.chunk_by_id(i).status == "current" for i in ids)


def test_synonyms_still_work(agent_pkg):
    assert top_doc(agent_pkg, "How do I wash my waterproof jacket?") == "manual_ridgeline_shell"


def test_doc_type_filter(agent_pkg):
    ids = agent_pkg.retrieval.retrieve("tent", doc_type="review")
    assert ids and all(store.chunk_by_id(i).doc_type == "review" for i in ids)
