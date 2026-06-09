"""
Generate a grounded answer from retrieved chunks using Groq.

Grounding is enforced in two ways:
  1. The system prompt explicitly forbids answering outside the provided context.
  2. Source filenames are appended programmatically — not left to the model.
"""

import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL = "llama-3.3-70b-versatile"

_client = None


def _get_client():
    global _client
    if _client is None:
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise EnvironmentError("GROQ_API_KEY is not set. Copy .env.example to .env and add your key.")
        _client = Groq(api_key=api_key)
    return _client


SYSTEM_PROMPT = """You are a knowledgeable assistant helping students at UNCG find reliable information about courses and professors.

Answer ONLY using the information provided in the source documents below. Do not draw on any outside knowledge or training data. Do not guess or speculate.

If the documents do not contain enough information to answer the question, respond with exactly:
"I don't have enough information in my sources to answer that."

Be concise and direct. Quote or paraphrase the documents when relevant."""


def generate(query: str, chunks: list[dict]) -> dict:
    """
    Generate an answer grounded in `chunks`.

    Returns:
        {answer: str, sources: list[str]}
    """
    if not chunks:
        return {
            "answer": "I don't have enough information in my sources to answer that.",
            "sources": [],
        }

    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        context_parts.append(f"[Document {i} — {chunk['source']}]\n{chunk['text']}")
    context = "\n\n".join(context_parts)

    user_message = f"Source documents:\n\n{context}\n\nQuestion: {query}"

    response = _get_client().chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        temperature=0.2,
        max_tokens=512,
    )

    answer = response.choices[0].message.content.strip()

    unique_sources = list(dict.fromkeys(c["source"] for c in chunks))

    return {"answer": answer, "sources": unique_sources}
