"""
Split documents into overlapping chunks suited for short review-style text.

Strategy:
  1. Split on paragraph boundaries (double newline).
  2. Cap each paragraph at MAX_CHARS; if longer, split on sentence boundaries.
  3. Carry the last sentence of each chunk into the start of the next (overlap).

This fits review corpora: reviews are already paragraph-sized thoughts, so
splitting on paragraphs first preserves the natural unit of meaning.
"""

import re
import random
from ingest import load_documents

MAX_CHARS = 400
OVERLAP_SENTENCES = 1


def _split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def _split_paragraph(para: str) -> list[str]:
    if len(para) <= MAX_CHARS:
        return [para]
    sentences = _split_sentences(para)
    chunks = []
    current = ""
    for sent in sentences:
        if current and len(current) + 1 + len(sent) > MAX_CHARS:
            chunks.append(current.strip())
            current = sent
        else:
            current = (current + " " + sent).strip() if current else sent
    if current:
        chunks.append(current.strip())
    return chunks


def chunk_documents(documents: list[dict]) -> list[dict]:
    """Return a list of {text, source, chunk_index} dicts."""
    all_chunks = []
    for doc in documents:
        paragraphs = [p.strip() for p in doc["text"].split("\n\n") if p.strip()]
        raw_chunks = []
        for para in paragraphs:
            raw_chunks.extend(_split_paragraph(para))

        # Add overlap: prepend last sentence of previous chunk to current chunk
        overlap_text = ""
        for i, chunk_text in enumerate(raw_chunks):
            if overlap_text:
                chunk_text = overlap_text + " " + chunk_text
            sentences = _split_sentences(chunk_text)
            overlap_text = sentences[-1] if sentences else ""

            all_chunks.append({
                "text": chunk_text.strip(),
                "source": doc["source"],
                "chunk_index": i,
            })

    return [c for c in all_chunks if len(c["text"]) > 20]


if __name__ == "__main__":
    documents = load_documents()
    chunks = chunk_documents(documents)
    print(f"\nTotal chunks: {len(chunks)}")
    print("\n--- 5 random sample chunks ---\n")
    sample = random.sample(chunks, min(5, len(chunks)))
    for i, c in enumerate(sample, 1):
        print(f"[{i}] Source: {c['source']}  |  chunk #{c['chunk_index']}")
        print(c["text"])
        print()
