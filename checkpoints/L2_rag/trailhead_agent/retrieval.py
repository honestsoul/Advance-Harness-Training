"""Levels 2 and 3: retrieval.

Level 2 is done here: RAG with vector search only. Chroma turns the question
into a vector and returns the passages closest in meaning. It understands
meaning well, but it treats product codes like TH4471 and TH4417 as near
twins, and it happily returns the superseded 2024 returns policy.

YOUR TASK (level 3, hybrid)
  1. Add BM25 keyword search            -> bm25_search()
  2. Fuse both result lists with RRF     -> rrf_fuse()
  3. Filter out superseded documents and apply doc_type and sku filters
  4. Rerank: boost chunks whose SKU matches the query
Stuck? Compare with checkpoints/L3_hybrid/trailhead_agent/retrieval.py
"""

from __future__ import annotations

from trailhead_core import store

from . import guardrails

INSTRUCTION = """Retrieval:
Use search_docs for questions about policies, product manuals and reviews."""

TOP_K = 3


def retrieve(query: str, doc_type: str = "", sku: str = "", top_k: int = TOP_K) -> list[str]:
    """Return the best chunk ids. The offline retrieval eval calls this directly."""
    # TODO(level 3): this ignores doc_type and sku, and never checks chunk.status
    res = store.vector_collection().query(query_texts=[query], n_results=top_k)
    return res["ids"][0]


def search_docs(query: str, doc_type: str = "", sku: str = "") -> dict:
    """Search Trailhead Supply's policies, product manuals, FAQs and customer reviews.

    Args:
        query: What to look for, in plain words.
        doc_type: Optional. One of "policy", "manual", "review" or "faq".
        sku: Optional product code such as "TH4471".

    Returns:
        The most relevant passages with their source id and title.
    """
    passages = []
    for cid in retrieve(query, doc_type=doc_type, sku=sku):
        c = store.chunk_by_id(cid)
        passages.append({"source": cid, "title": c.title, "text": guardrails.screen_retrieved(c)})
    return {"query": query, "results": passages}
