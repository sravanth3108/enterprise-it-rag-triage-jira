import os
from pathlib import Path

import chromadb

DB_DIR = "./chroma_db"
COLLECTION_NAME = "KB_articles"
DOCS_DIR = Path(__file__).parent / "docs"
# Optional relevance cutoff (cosine distance). Unset = no cutoff.
MAX_DISTANCE = float(os.getenv("MAX_DISTANCE") or "inf")


def retrieve(query: str, n_results: int = 1) -> list[dict]:
    client = chromadb.PersistentClient(path=DB_DIR)
    collection = client.get_collection(name=COLLECTION_NAME)

    results = collection.query(
        query_texts=[query],
        n_results=n_results,
    )

    matches = []
    seen = set()
    for meta, distance in zip(results["metadatas"][0], results["distances"][0]):
        source = meta["source"]
        if source in seen or distance > MAX_DISTANCE:
            continue
        seen.add(source)
        matches.append({
            "source": source,
            "distance": round(distance, 4),
            "text": (DOCS_DIR / source).read_text(encoding="utf-8"),
        })
    return matches
