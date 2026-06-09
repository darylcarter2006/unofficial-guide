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

- **Chunk size:** 400 characters max per chunk
- **Overlap:** 1 sentence carried from the end of the previous chunk into the start of the next
- **Split order:** First on paragraph boundaries (`\n\n`), then on sentence boundaries if a paragraph exceeds the cap

The documents are organized around clear paragraph breaks — each paragraph typically makes one point (a specific rule, a tip, a cost). Splitting on those natural breaks first means each chunk already contains a coherent thought rather than cutting mid-idea. A flat character count would slice through bullet-point lists, leaving one chunk with the header ("PERMIT TYPES") and another with the actual permit names, so neither chunk alone answers a retrieval query.

Chunks that are too small (say, 100 characters) don't carry enough context for the embedding model to distinguish one topic from another — a chunk that just says "All Access Blue" matches too many unrelated queries. Chunks that are too large (say, 800+ characters) blend multiple topics into one embedding: a chunk covering meal plan prices, Flex rules, and cancellation policy all at once ends up representing none of them precisely, so it gets retrieved for the wrong queries or ranks too low for the right ones.

The 400-character cap fits naturally because most paragraphs in these documents are already in that range. The one-sentence overlap handles edge cases where a key fact sits at the very end of one paragraph and its context is in the next — both the ending chunk and the starting chunk share that bridging sentence.

## Retrieval Approach

- **Embedding model:** `all-MiniLM-L6-v2` via `sentence-transformers` (runs locally, no API key)
- **Vector store:** ChromaDB (local persistent storage)
- **Top-k:** 5 chunks per query

For a production deployment with real users, I would weigh accuracy on informal student language first — this corpus uses abbreviations like "the caf," "Flex," and "GTA" that general-purpose embedding models may not represent well. I would also consider context window length: `all-MiniLM-L6-v2` handles up to 256 tokens, which is fine for 400-character chunks but would break down for longer documents. Multilingual support would not be a priority for a UNCG-specific guide, but latency and cost per query would matter at scale — a local model like this one costs nothing per query, while an API-based model like OpenAI's `text-embedding-3-large` costs money each time and introduces network latency. For a high-accuracy production system where the corpus grows significantly, I'd consider the tradeoff: `text-embedding-3-large` is more accurate on domain-specific text but requires API calls and a budget, whereas a larger local model like `all-mpnet-base-v2` is a free middle ground with better accuracy than `all-MiniLM-L6-v2`.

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

| # | Question | Expected Answer |
|---|----------|----------------|
| 1 | What happens if I register for the wrong parking permit type? | The permit gets canceled immediately and you can only register for whatever permit types are still available at that time — which may not include what you originally wanted. |
| 2 | Is there free bus transportation for UNCG students, and how do I use it? | Yes. UNCG students ride GTA (Greensboro Transit Authority) buses fare-free by showing a valid SpartanCard ID. A UMO code is used to access the benefit; without the ID, single rides cost $1.50. |
| 3 | What meal plan do on-campus residential students get assigned by default, and how much does it cost? | All Access Blue is the default plan for all residential students, at $2,462 per semester. It includes unlimited Fountain View access, 80 BLUE Spartan Meals, 16 GOLD Spartan Meals, and $350 Flex. |
| 4 | What do students say are the main problems with living in on-campus dorms at UNCG? | Mold, bugs, and thin walls — especially in older residence halls. These issues are documented in Niche.com reviews. Students are advised to submit a FIXT maintenance request with photos immediately on move-in. |
| 5 | How do I find out who my academic advisor is at UNCG? | Log into UNCGenie, go to Student Main Menu, and open Degree Works — your advisor's name appears at the top of the evaluation. You can also find advising center contact info through Spartan Central. |

## Anticipated Challenges

1. **Fact fragmentation at chunk boundaries.** Some documents list structured data (like meal plan options) as sequential paragraphs. A key label — like "(DEFAULT)" marking the All Access Blue plan — could fall at the end of one chunk while the associated price is in the next. If retrieval surfaces the wrong chunk first, the LLM may fail to synthesize the complete fact even though the information exists in the corpus. This happened with Q3 during evaluation, where the model said the default plan was "not explicitly stated" despite it being in the documents.

2. **Informal-to-formal term mismatch.** Students asking about "the caf," "Spartan buses," or "the deck" use language that differs from the document text ("Fountain View Dining Hall," "GTA buses," "Walker Deck"). The semantic embedding model reduces this gap compared to keyword search, but with a small corpus and informal queries, paraphrasing can still push relevant chunks below the top-5 cutoff.

## AI Tool Plan

| Pipeline stage | What I gave the AI | What I asked it to produce |
|---------------|----------------------|----------------------------|
| ingest.py | My Documents section (file types, sources, what nav text to strip) and my Chunking Strategy section | A script that loads all .txt files from a `documents/` folder, strips navigation artifacts and blank lines using regex, and returns a list of `{text, source}` dicts |
| chunk.py | My Chunking Strategy section and the pipeline diagram | A `chunk_documents()` function that splits on `\n\n` first, caps at 400 characters using sentence-boundary splitting, and carries the last sentence of each chunk into the next as overlap |
| embed.py + retrieve.py | My Retrieval Approach section (model name, vector store, top-k) | A `build_index()` function that embeds chunks with `all-MiniLM-L6-v2` and stores them in ChromaDB with source metadata, plus a `retrieve()` function that embeds a query and returns the top-5 matching chunks with distance scores |
| generate.py | My grounding requirement ("answer only from context, decline if not present"), the Groq model name, and a description of programmatic source attribution | A `generate()` function with a strict system prompt, Groq API call, and source list appended from chunk metadata — not left to the model to produce |
| app.py | The Gradio UI requirements (text input, answer output, sources output) and the `ask()` function signature | A Gradio Blocks layout with a question textbox, Ask button, answer output, and sources output; `inp.submit()` wired so Enter also triggers the query |
