"""Module 1: hybrid retrieval (finished version).

Pipeline: BM25 keyword search + Chroma vector search, fused with reciprocal
rank fusion, filtered on metadata, then reranked.

    query ──► BM25 top 10 ──┐
          └─► vector top 10 ─┴─► RRF fuse ─► filter ─► rerank ─► top 4 passages
"""

from __future__ import annotations

import re
from functools import lru_cache

from rank_bm25 import BM25Okapi

from trailhead_core import store

from . import guardrails

INSTRUCTION = """Retrieval:
Use search_docs for questions about policies, product manuals and reviews.
Pass doc_type="policy", "manual", "review" or "faq" when the question clearly needs one kind.
Pass sku when the question names a product code like TH4471.
Quote the source id of every passage you rely on."""

SKU_RE = re.compile(r"\bTH\d{4}\b", re.I)
TOKEN_RE = re.compile(r"[a-z0-9]+")
CANDIDATES = 10
TOP_K = 4
RRF_K = 60


def _stem(word: str) -> str:
    """A tiny suffix stripper so "returns", "returned" and "return" match."""
    for suffix in ("ing", "ed", "es", "s"):
        if len(word) > 4 and word.endswith(suffix):
            return word[: -len(suffix)]
    return word


def tokenize(text: str) -> list[str]:
    return [_stem(w) for w in TOKEN_RE.findall(text.lower())]


# ---------------------------------------------------------------- keyword search


@lru_cache(maxsize=1)
def _bm25() -> tuple[BM25Okapi, tuple[str, ...]]:
    chunks = store.load_chunks()
    corpus = [tokenize(f"{c.title} {c.text} {' '.join(c.skus)}") for c in chunks]
    return BM25Okapi(corpus), tuple(c.chunk_id for c in chunks)


def bm25_search(query: str, k: int = CANDIDATES) -> list[str]:
    bm25, ids = _bm25()
    scores = bm25.get_scores(tokenize(query))
    ranked = sorted(zip(ids, scores), key=lambda t: t[1], reverse=True)
    return [cid for cid, s in ranked[:k] if s > 0]


# ---------------------------------------------------------------- vector search


def vector_search(query: str, k: int = CANDIDATES) -> list[str]:
    res = store.vector_collection().query(query_texts=[query], n_results=k)
    return res["ids"][0]


# ---------------------------------------------------------------- fusion, filters, rerank


def rrf_fuse(rankings: list[list[str]], k: int = RRF_K) -> dict[str, float]:
    """Reciprocal rank fusion: each list votes 1 / (k + rank) for every item."""
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, cid in enumerate(ranking, start=1):
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
    return scores


def passes_filters(chunk: store.Chunk, doc_type: str = "", sku: str = "") -> bool:
    if chunk.status != "current":  # drop superseded documents, like the 2024 returns policy
        return False
    if doc_type and chunk.doc_type != doc_type:
        return False
    if sku and chunk.skus and sku.upper() not in chunk.skus:
        return False
    return True


def rerank(query: str, scored: dict[str, float]) -> list[tuple[str, float]]:
    """A small feature reranker. Swap in a cross encoder or an LLM judge here."""
    q_terms = set(tokenize(query))
    q_skus = {s.upper() for s in SKU_RE.findall(query)}
    out = []
    for cid, base in scored.items():
        c = store.chunk_by_id(cid)
        bonus = 0.0
        if q_skus & set(c.skus):
            bonus += 0.03  # exact product code match beats a similar sounding product
        heading = set(tokenize(f"{c.title} {c.section}"))
        if q_terms:
            bonus += 0.01 * len(q_terms & heading) / len(q_terms)
        out.append((cid, base + bonus))
    return sorted(out, key=lambda t: t[1], reverse=True)


def retrieve(query: str, doc_type: str = "", sku: str = "", top_k: int = TOP_K) -> list[str]:
    """Return the best chunk ids. The offline retrieval eval calls this directly."""
    if not sku:
        found = SKU_RE.findall(query)
        sku = found[0].upper() if found else ""
    fused = rrf_fuse([bm25_search(query), vector_search(query)])
    kept = {cid: s for cid, s in fused.items() if passes_filters(store.chunk_by_id(cid), doc_type, sku)}
    return [cid for cid, _ in rerank(query, kept)[:top_k]]


def search_docs(query: str, doc_type: str = "", sku: str = "") -> dict:
    """Search Trailhead Supply's policies, product manuals, FAQs and customer reviews.

    Args:
        query: What to look for, in plain words.
        doc_type: Optional. One of "policy", "manual", "review" or "faq".
        sku: Optional product code such as "TH4471".

    Returns:
        Up to four passages with their source id, title and trust level.
    """
    passages = []
    for cid in retrieve(query, doc_type=doc_type, sku=sku):
        c = store.chunk_by_id(cid)
        passages.append(
            {
                "source": cid,
                "title": c.title,
                "updated": c.updated,
                "trust": c.trust,
                "text": guardrails.screen_retrieved(c),
            }
        )
    return {"query": query, "results": passages}
