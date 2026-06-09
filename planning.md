# Planning: UNCG Unofficial Guide

## Domain

UNCG campus survival knowledge — dining halls, off-campus housing, parking, and academic advising. This knowledge is valuable because UNCG's official resources (websites, handbooks, orientation packets) tell you the rules but not the reality. They won't tell you that Chick-fil-A sells out by 2pm, that certain dorms have mold problems, that commuter permits get canceled if you pick the wrong type, or that you need to see your advisor in the first week of the advising window or you'll lose the courses you want. Students share this through word of mouth and Reddit threads, but there's no single searchable place to find it.

## Documents

| File | Source URL | Description |
|------|-----------|-------------|
| dining_fountain_view.txt | uncg.fandom.com/wiki/Fountain_View_Dining_Hall, uncg.edu/news/dining-services | Main dining hall hours, food quality, student feedback, petition |
| dining_meal_plans.txt | businesscenter.uncg.edu/spartancard/meal-plans-flex/ | All meal plan options, prices, Flex rules, one-change policy |
| dining_locations_euc.txt | euc.uncg.edu, dineoncampus.com/uncg | EUC Food Court vendors, Spartan Market tips, Starbucks, Bojangles |
| dining_student_opinions.txt | change.org petition, niche.com reviews, voice-to-vision 2023 | Student complaints, Fried Chicken Wednesday, Spartan Market prices |
| housing_on_campus.txt | hrl.uncg.edu, uncg.edu/campus-life/hacks-for-students-moving-to-college/ | Spring Garden Apartments details, move-in hacks, what not to bring |
| housing_off_campus.txt | apartmentlist.com, apartments.com, university-property-greensboro.com | Reynolds Place, Spring Garden Station, The Edge, price ranges |
| housing_choosing_tips.txt | hrl.uncg.edu, niche.com reviews | On vs off-campus decision guide, mold/noise red flags, neighborhood ratings |
| parking_permits.txt | parkingpermits.uncg.edu (2026–27) | Permit types, eligibility rules, billing, common mistakes |
| parking_transportation.txt | parking.uncg.edu/transportation/, uncg.edu/campus-life-resources/parking-transportation/ | GTA free buses, Spartan Chariots, decks, carpool club, EV charging |
| parking_tickets_appeals.txt | parkingpermits.uncg.edu, student community knowledge | Common violations, appeal process, free evening lots, student tips |
| advising_academic.txt | success.uncg.edu/advising-for-students/, spartancentral.uncg.edu/degree-planning/ | Degree Works guide, catalog year, Schedule Hero, how to change majors |
| advising_student_resources.txt | spartancentral.uncg.edu/student-resources/ | All key campus offices with contacts, digital tools overview |
| advising_exploratory_firstyear.txt | studentsfirst.uncg.edu, newstudents.uncg.edu | SOAR orientation, undecided major advising, registration window strategy |
| campus_survival_general.txt | uncg.edu/featured/five-ways-to-settle-into-life-at-the-g/, niche.com | General freshman tips, NAV1GATE guide, Tate Street, Greensboro overview |

## Chunking Strategy

[State your chunk size, overlap, and explain why those choices fit your documents.]

- **Chunk size:** 400 characters max per chunk
- **Overlap:** 1 sentence carried from the end of the previous chunk into the start of the next
- **Split order:** First on paragraph boundaries (`\n\n`), then on sentence boundaries if a paragraph exceeds the cap
- **Why this fits:** [Explain in your own words — why does paragraph-first splitting make sense for short review text? What would happen with too-small chunks? Too-large?]

## Retrieval Approach

- **Embedding model:** `all-MiniLM-L6-v2` via `sentence-transformers` (runs locally, no API key)
- **Vector store:** ChromaDB (local persistent storage)
- **Top-k:** 5 chunks per query
- **Production tradeoffs:** [If you were choosing an embedding model for a real deployment — not a free local one — what would you weigh? Consider: accuracy on domain-specific text, context length limits, multilingual support, latency, cost per query.]

## Architecture

```
documents/*.txt
       │
       ▼
ingest.py      → load + clean raw text
       │
       ▼
chunk.py       → split into overlapping chunks (400 char, 1-sentence overlap)
       │
       ▼
embed.py       → all-MiniLM-L6-v2 embeddings → ChromaDB
       │
       ▼
retrieve.py    → cosine similarity search, top-5 results
       │
       ▼
generate.py    → Groq llama-3.3-70b-versatile, grounded system prompt
       │
       ▼
app.py         → Gradio web UI (http://localhost:7860)
```

## Evaluation Plan

[Each question must have a specific expected answer you can verify by reading your documents. "What professors are good?" is too vague — "Does Professor X curve exams?" is testable.]

| # | Question | Expected Answer |
|---|----------|----------------|
| 1 | | |
| 2 | | |
| 3 | | |
| 4 | | |
| 5 | | |

## Anticipated Challenges

[Name at least two specific risks. Examples to consider: noisy document text, chunk boundaries splitting key facts, nickname vs. formal name mismatches, off-topic retrieval.]

1.
2.

## AI Tool Plan

[Describe which parts of the pipeline you'll use an AI tool to help implement, what you'll give it as input, and what you expect it to produce. "I'll use AI to help me code" is not a plan.]

| Pipeline stage | What I'll give the AI | What I expect it to produce |
|---------------|----------------------|----------------------------|
| ingest.py | My Documents section + chunking strategy | Script that loads .txt files and cleans nav/boilerplate text |
| chunk.py | My Chunking Strategy section + pipeline diagram | chunk_documents() using paragraph splits and 1-sentence overlap |
| embed.py + retrieve.py | My Retrieval Approach section | ChromaDB setup, SentenceTransformer embedding, cosine query |
| generate.py | My grounding requirement + Groq model name | generate() with system prompt, source attribution appended programmatically |
| app.py | Gradio requirements + ask() function signature | Gradio Blocks UI with question input, answer, and sources output |
