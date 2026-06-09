"""
Load and clean raw .txt documents from the documents/ directory.
"""

import re
from pathlib import Path


DOCUMENTS_DIR = Path(__file__).parent / "documents"


def _clean(text: str) -> str:
    # Collapse 3+ blank lines to 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Strip lines that are clearly navigation artifacts
    lines = []
    skip_patterns = re.compile(
        r"^(share|reply|permalink|save|report|give award|follow|unfollow|"
        r"cookie|privacy policy|terms of service|sign in|log in|sign up|"
        r"advertisement|sponsored|promoted|\d+ (points?|comments?|votes?)|"
        r"submitted by|posted by|crossposted|more posts from)",
        re.IGNORECASE,
    )
    for line in text.splitlines():
        stripped = line.strip()
        if stripped and not skip_patterns.match(stripped):
            lines.append(stripped)
    return "\n".join(lines).strip()


def load_documents() -> list[dict]:
    """Return a list of {text, source} dicts from documents/."""
    docs = []
    for path in sorted(DOCUMENTS_DIR.glob("*.txt")):
        raw = path.read_text(encoding="utf-8", errors="replace")
        cleaned = _clean(raw)
        if len(cleaned) < 50:
            print(f"  [skip] {path.name} — too short after cleaning ({len(cleaned)} chars)")
            continue
        docs.append({"text": cleaned, "source": path.name})
        print(f"  [ok]   {path.name} — {len(cleaned):,} chars")
    return docs


if __name__ == "__main__":
    print("Loading documents...")
    documents = load_documents()
    print(f"\nLoaded {len(documents)} document(s).")
    if documents:
        print("\n--- Sample from first document ---")
        print(documents[0]["text"][:500])
