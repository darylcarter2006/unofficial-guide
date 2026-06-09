# UNCG Unofficial Guide

> A RAG system that makes student-generated knowledge about UNCG courses and professors searchable and answerable.

Ask a plain-language question. Get a grounded, cited answer drawn from real student documents.

---

## Domain and Document Sources

[Describe your domain in 2–3 sentences. What kind of student knowledge does this system make searchable? Why is it hard to find through official channels?]

**Sources:**

| File | Source URL | Description |
|------|-----------|-------------|
| | | |

---

## Chunking Strategy

- **Chunk size:** 400 characters max
- **Overlap:** 1 sentence from the end of the previous chunk
- **Split order:** Paragraph boundaries first, then sentence boundaries if oversized

[In your own words: why does this strategy fit your document type? What would break if chunks were smaller? Larger?]

**Sample chunks:**

[Paste 5 labeled chunks here, each with its source document name.]

---

## Embedding Model

- **Model:** `all-MiniLM-L6-v2` (sentence-transformers, runs locally)
- **Vector store:** ChromaDB (persistent local storage)

**Production tradeoffs:** [If cost wasn't a constraint, what factors would you weigh when choosing an embedding model for production? Think: accuracy on domain-specific text, multilingual support, context window size, latency, and cost per query.]

---

## Retrieval Test Results

[For at least 3 of your test queries, paste the query and the top returned chunks. For at least 2 of them, explain in a sentence why those chunks are relevant.]

**Query 1:** ...

Top chunks:
1. [chunk text] — Source: ...

Why relevant: ...

---

## Grounded Generation

[Explain how grounding is enforced in your system. Describe your system prompt and how source attribution is added to every response.]

**Example response (grounded):**

> [Paste an actual system response here, with sources visible]

**Out-of-scope query (refusal):**

> [Paste an example where the system correctly declines to answer]

---

## Query Interface

The interface is a Gradio web app (`python app.py`, opens at `http://localhost:7860`).

- **Input:** A free-text question in the text box
- **Output:** An answer grounded in retrieved documents, plus a list of source filenames

**Sample interaction:**

> **Question:** Does Professor Smith curve exams?
>
> **Answer:** [paste actual answer]
>
> **Sources:** rmp_smith.txt

---

## Evaluation Report

| # | Question | Expected Answer | System Response | Accuracy |
|---|----------|----------------|----------------|----------|
| 1 | | | | Accurate / Partially accurate / Inaccurate |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

**Failure case analysis:**

[Identify at least one question where retrieval or generation failed. Explain specifically why — not just "the answer was wrong," but which stage of the pipeline failed and why.]

---

## Spec Reflection

**How the spec helped:** [One way your planning.md directly guided your implementation choices.]

**Where implementation diverged:** [One place you changed course from your spec, and why.]

---

## AI Tool Usage

[Describe at least 2 specific instances: what you asked the AI tool to do, what it produced, and what you changed or corrected.]

**Instance 1:**
- What I asked: ...
- What it produced: ...
- What I changed: ...

**Instance 2:**
- What I asked: ...
- What it produced: ...
- What I changed: ...

---

## Setup

```bash
git clone https://github.com/YOUR-USERNAME/unofficial-guide.git
cd unofficial-guide
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then add your GROQ_API_KEY
```

**Build the index (run once after adding documents):**
```bash
python embed.py
```

**Run the app:**
```bash
python app.py
```

**Test retrieval only:**
```bash
python retrieve.py "Does Professor Smith curve exams?"
```

**Test end-to-end from the command line:**
```bash
python query.py "What is the workload like in CSC 339?"
```
