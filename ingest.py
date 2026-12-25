from pathlib import Path
import chromadb as chromadb

DOCS_DIR = Path("docs")
DB_DIR = "./chroma_db"
COLLECTION_NAME = "KB_articles"

def chunk_text(text:str, chunk_size:int=450, overlap: int = 80 ) -> list[str]:
    chunks = []
    start = 0
    text_length = len(text)
    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks

def main():
    client = chromadb.PersistentClient(path=DB_DIR)
    if COLLECTION_NAME in [c.name for c in client.list_collections()]:
        client.delete_collection(COLLECTION_NAME)
    collection = client.create_collection(
        name=COLLECTION_NAME,
        configuration={"hnsw": {"space": "cosine"}},
)

    ids=[]
    documents=[]
    metadatas=[]

    for md_files in sorted(DOCS_DIR.glob("*.md")):
            content = md_files.read_text(encoding="utf-8")
            chunks = chunk_text(content)
            for i, chunk in enumerate(chunks):
                ids.append(f"{md_files.stem}_{i}")
                documents.append(chunk)
                metadatas.append({"source": md_files.name, "chunk_index": i })
    if not documents:
        print("No markdown files found in docs/")
        return

    collection.upsert(
        documents=documents,
        ids=ids,
        metadatas=metadatas
    )

    print(f"Indexed {len(documents)} chunks from {DOCS_DIR}/ into {COLLECTION_NAME}'.")

if __name__ == "__main__":
    main()