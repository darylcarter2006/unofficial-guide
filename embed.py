"""
Embed chunks with all-MiniLM-L6-v2 and store them in a local ChromaDB collection.

Run this once (or re-run to rebuild) before querying. The ChromaDB data is
persisted to ./chroma_db/ so subsequent queries don't re-embed.
"""

from sentence_transformers import SentenceTransformer
import chromadb
from ingest import load_documents
from chunk import chunk_documents

CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "unofficial_guide"
MODEL_NAME = "all-MiniLM-L6-v2"


def build_index() -> None:
    print("Loading and chunking documents...")
    documents = load_documents()
    chunks = chunk_documents(documents)
    print(f"  {len(chunks)} chunks ready for embedding.\n")

    print(f"Loading embedding model ({MODEL_NAME})...")
    model = SentenceTransformer(MODEL_NAME)

    print("Embedding chunks...")
    texts = [c["text"] for c in chunks]
    embeddings = model.encode(texts, show_progress_bar=True, convert_to_list=True)

    print("\nStoring in ChromaDB...")
    client = chromadb.PersistentClient(path=CHROMA_PATH)

    # Drop and recreate so a re-run starts fresh
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    ids = [f"{c['source']}__chunk_{c['chunk_index']}" for c in chunks]
    metadatas = [{"source": c["source"], "chunk_index": c["chunk_index"]} for c in chunks]

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
    )

    print(f"Done. {len(chunks)} chunks stored in '{COLLECTION_NAME}'.")


if __name__ == "__main__":
    build_index()
