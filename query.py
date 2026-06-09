"""
End-to-end ask() function: retrieve → generate.

Usage:
    python query.py "Does Professor Smith curve exams?"
"""

import sys
from retrieve import retrieve
from generate import generate


def ask(question: str, k: int = 5) -> dict:
    """
    Return {answer, sources, chunks} for a given question.
    """
    chunks = retrieve(question, k=k)
    result = generate(question, chunks)
    result["chunks"] = chunks
    return result


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "What professors give the most useful feedback?"
    print(f"Question: {question}\n")
    result = ask(question)
    print(f"Answer:\n{result['answer']}\n")
    print("Sources:")
    for s in result["sources"]:
        print(f"  • {s}")
