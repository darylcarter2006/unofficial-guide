"""
Semantic retrieval from the ChromaDB collection.

Usage:
    python retrieve.py "What do students say about Professor Smith's exams?"
"""

import sys
from sentence_transformers import SentenceTransformer
import chromadb

CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "unofficial_guide"
MODEL_NAME = "all-MiniLM-L6-v2"
TOP_K = 5

_model = None
_collection = None


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def _get_collection():
    global _collection
    if _collection is None:
        client = chromadb.PersistentClient(path=CHROMA_PATH)
        _collection = client.get_collection(COLLECTION_NAME)
    return _collection


def retrieve(query: str, k: int = TOP_K) -> list[dict]:
    """
    Return the top-k chunks most relevant to query.
    Each result: {text, source, chunk_index, distance}
    """
    model = _get_model()
    collection = _get_collection()

    query_embedding = model.encode(query, convert_to_list=True)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )

    chunks = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        chunks.append({
            "text": doc,
            "source": meta["source"],
            "chunk_index": meta["chunk_index"],
            "distance": round(dist, 4),
        })
    return chunks


if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "What professors are good at giving feedback?"
    print(f"Query: {query}\n")
    results = retrieve(query)
    for i, r in enumerate(results, 1):
        print(f"[{i}] Source: {r['source']}  |  distance: {r['distance']}")
        print(r["text"])
        print()
