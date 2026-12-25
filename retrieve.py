import chromadb

DB_DIR = "./chroma_db"
COLLECTION_NAME = "KB_articles"


def retrieve(query: str, n_results: int = 2) -> list[dict]:
    client = chromadb.PersistentClient(path=DB_DIR)
    collection = client.get_collection(name=COLLECTION_NAME)

    results = collection.query(
        query_texts=[query],
        n_results=n_results,
    )

    matches = []
    for i in range(len(results["documents"][0])):
        matches.append({
            "source": results["metadatas"][0][i]["source"],
            "chunk_index": results["metadatas"][0][i]["chunk_index"],
            "distance": round(results["distances"][0][i], 4),
            "text": results["documents"][0][i],
        })
    return matches
