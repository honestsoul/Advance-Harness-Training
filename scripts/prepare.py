"""Build the store database, seed memory and warm the vector index.

Runs automatically when the Codespace is created. Safe to run again: it
restores everything to the starting state.
"""

from trailhead_core import store


def main() -> None:
    store.reset_all()
    print("store.db and memory.db rebuilt")
    col = store.vector_collection()
    print(f"vector index ready: {col.count()} chunks from {len({c.doc_id for c in store.load_chunks()})} documents")


if __name__ == "__main__":
    main()
