"""Levels 2 and 3: retrieval (starter version).

Right now the agent has no retrieval at all. search_docs exists, but
retrieve() returns nothing, so Gemini answers from memory and guesses.

YOUR TASK (level 2, RAG)
  1. In retrieve(), ask the Chroma collection for the top_k passages closest
     in meaning to the question:
         store.vector_collection().query(query_texts=[query], n_results=top_k)
  2. Return the list of chunk ids from the result
Then level 3 makes it hybrid.
Stuck? Compare with checkpoints/L2_rag/trailhead_agent/retrieval.py
"""

from __future__ import annotations

from trailhead_core import store

from . import guardrails

INSTRUCTION = """Retrieval:
Use search_docs for questions about policies, product manuals and reviews."""

TOP_K = 3


def retrieve(query: str, doc_type: str = "", sku: str = "", top_k: int = TOP_K) -> list[str]:
    """Return the best chunk ids. The offline retrieval eval calls this directly."""
    # TODO(level 2): vector search over the documents with Chroma
    return []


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
