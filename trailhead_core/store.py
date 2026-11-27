"""Store data: documents, the SQLite database, the vector index and memory seed.

Everything here is deterministic so that every attendee sees the same failures.
"""

from __future__ import annotations

import csv
import re
import sqlite3
from dataclasses import dataclass, field
from functools import lru_cache

from . import paths

# ---------------------------------------------------------------- documents


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    title: str
    section: str
    text: str
    doc_type: str
    status: str
    category: str
    skus: list[str] = field(default_factory=list)
    updated: str = ""

    @property
    def trust(self) -> str:
        """Reviews are written by the public, so they are untrusted input."""
        return "untrusted" if self.doc_type == "review" else "trusted"

    def metadata(self) -> dict:
        return {
            "doc_id": self.doc_id,
            "title": self.title,
            "section": self.section,
            "doc_type": self.doc_type,
            "status": self.status,
            "category": self.category,
            "skus": ",".join(self.skus),
            "updated": self.updated,
        }


def _parse_front_matter(raw: str) -> tuple[dict, str]:
    meta: dict[str, str] = {}
    body = raw
    if raw.startswith("---"):
        _, fm, body = raw.split("---", 2)
        for line in fm.strip().splitlines():
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
    return meta, body.strip()


@lru_cache(maxsize=1)
def load_chunks() -> tuple[Chunk, ...]:
    """Split every document into one chunk per ## section."""
    chunks: list[Chunk] = []
    for path in sorted(paths.DOCS_DIR.glob("*.md")):
        meta, body = _parse_front_matter(path.read_text())
        sections = re.split(r"^## ", body, flags=re.M)
        for i, sec in enumerate(s for s in sections if s.strip()):
            heading, _, text = sec.partition("\n")
            chunks.append(
                Chunk(
                    chunk_id=f"{meta['id']}#{i}",
                    doc_id=meta["id"],
                    title=meta["title"],
                    section=heading.strip(),
                    text=f"{heading.strip()}\n{text.strip()}",
                    doc_type=meta.get("doc_type", ""),
                    status=meta.get("status", "current"),
                    category=meta.get("category", ""),
                    skus=[s.strip() for s in meta.get("skus", "").split(",") if s.strip()],
                    updated=meta.get("updated", ""),
                )
            )
    return tuple(chunks)


def chunk_by_id(chunk_id: str) -> Chunk:
    return next(c for c in load_chunks() if c.chunk_id == chunk_id)


# ---------------------------------------------------------------- vector index


@lru_cache(maxsize=1)
def vector_collection():
    """A persistent Chroma collection over all chunks.

    Uses Chroma's default local embedding model (all-MiniLM-L6-v2, ONNX), so
    vector search costs nothing and needs no API key. The model downloads once
    (about 80 MB) on first use.
    """
    import chromadb

    paths.ensure_runtime()
    client = chromadb.PersistentClient(path=str(paths.CHROMA_DIR))
    col = client.get_or_create_collection("trailhead_docs", metadata={"hnsw:space": "cosine"})
    chunks = load_chunks()
    if col.count() != len(chunks):
        existing = col.get()["ids"]
        if existing:
            col.delete(ids=existing)
        col.add(
            ids=[c.chunk_id for c in chunks],
            documents=[f"{c.title}. {c.text}" for c in chunks],
            metadatas=[c.metadata() for c in chunks],
        )
    return col


# ---------------------------------------------------------------- SQLite store


def _load_csv(con: sqlite3.Connection, table: str, filename: str) -> None:
    with open(paths.DATA_DIR / filename) as fh:
        rows = list(csv.DictReader(fh))
    cols = list(rows[0].keys())
    con.execute(f"DROP TABLE IF EXISTS {table}")
    con.execute(f"CREATE TABLE {table} ({', '.join(cols)})")
    con.executemany(
        f"INSERT INTO {table} VALUES ({', '.join('?' for _ in cols)})",
        [tuple(r[c] for c in cols) for r in rows],
    )


def build_store() -> None:
    """(Re)build the store database from the CSV files."""
    paths.ensure_runtime()
    con = sqlite3.connect(paths.STORE_DB)
    for table, fname in [
        ("products", "products.csv"),
        ("customers", "customers.csv"),
        ("orders", "orders.csv"),
        ("sales", "sales.csv"),
    ]:
        _load_csv(con, table, fname)
    con.executescript(
        """
        DROP TABLE IF EXISTS refunds;
        CREATE TABLE refunds (
            refund_id TEXT PRIMARY KEY, order_id TEXT, amount REAL, reason TEXT,
            idempotency_key TEXT UNIQUE, created_at TEXT
        );
        DROP TABLE IF EXISTS approvals;
        CREATE TABLE approvals (
            approval_id TEXT PRIMARY KEY, order_id TEXT, amount REAL, reason TEXT,
            status TEXT, created_at TEXT
        );
        """
    )
    con.commit()
    con.close()


def store() -> sqlite3.Connection:
    if not paths.STORE_DB.exists():
        build_store()
    con = sqlite3.connect(paths.STORE_DB)
    con.row_factory = sqlite3.Row
    return con


# ---------------------------------------------------------------- memory seed

# Facts remembered from earlier conversations. Maya Chen (C102) told the old
# assistant her Boone address in March, then moved to Asheville in November.
MEMORY_SEED = [
    ("C102", "shipping_address", "14 Oak Street, Boone NC", "2026-03-04T15:20:00"),
    ("C101", "shipping_address", "410 Elm Street, Denver CO", "2026-05-12T09:02:00"),
    ("C102", "preferred_contact", "email", "2026-03-04T15:21:00"),
    ("C104", "shipping_address", "1200 Lake Drive, Duluth MN", "2026-06-30T18:45:00"),
    ("C101", "favorite_category", "tents", "2026-05-12T09:05:00"),
    ("C102", "shipping_address", "88 Pine Ridge Road, Asheville NC", "2026-11-19T11:30:00"),
]


def reset_memory() -> None:
    """Restore memory.db to the seed facts. Both memory versions use this table."""
    paths.ensure_runtime()
    con = sqlite3.connect(paths.MEMORY_DB)
    con.executescript(
        """
        DROP TABLE IF EXISTS memories;
        CREATE TABLE memories (customer_id TEXT, key TEXT, value TEXT, updated_at TEXT);
        """
    )
    con.executemany("INSERT INTO memories VALUES (?, ?, ?, ?)", MEMORY_SEED)
    con.commit()
    con.close()


def memory_db() -> sqlite3.Connection:
    if not paths.MEMORY_DB.exists():
        reset_memory()
    con = sqlite3.connect(paths.MEMORY_DB)
    con.row_factory = sqlite3.Row
    return con


def reset_all() -> None:
    """Fresh store, memory and API state. The eval runs this before every case."""
    build_store()
    reset_memory()
    from . import fake_apis

    fake_apis.reset()
