# UNCG Unofficial Guide

> A RAG system that makes student-generated knowledge about UNCG campus life searchable and answerable.

Ask a plain-language question. Get a grounded, cited answer drawn from real student documents.

---

## Domain and Document Sources

The UNCG Unofficial Guide covers campus survival knowledge — dining halls, off-campus housing, parking, and academic advising. This is the kind of knowledge students share with each other through word of mouth, Reddit threads, and Niche reviews, but that never appears in official handbooks or university websites. The official sources tell you the rules; this system tells you what actually happens — that Chick-fil-A sells out by 2pm, that certain dorms have mold problems, that registering for the wrong parking permit type gets your permit canceled permanently, and that you need to see your advisor in the first week of the advising window or you lose the courses you want.

**Sources:**

| File | Source URL | Description |
|------|-----------|-------------|
| dining_fountain_view.txt | uncg.fandom.com/wiki/Fountain_View_Dining_Hall, uncg.edu/news/dining-services | Main dining hall hours, food quality, student feedback, 2019 petition |
| dining_meal_plans.txt | businesscenter.uncg.edu/spartancard/meal-plans-flex/ | All meal plan options, prices, Flex rules, one-change policy |
| dining_locations_euc.txt | euc.uncg.edu, dineoncampus.com/uncg | EUC Food Court vendors, Spartan Market pricing, Starbucks and Bojangles tips |
| dining_student_opinions.txt | change.org petition (109 signatures), niche.com reviews, Voice to Vision 2023 | Student complaints, Fried Chicken Wednesday, honest Spartan Market critique |
| housing_on_campus.txt | hrl.uncg.edu, uncg.edu/campus-life/hacks-for-students-moving-to-college/ | Spring Garden Apartments details, Stop Drop & Roll move-in program, what not to bring |
| housing_off_campus.txt | apartmentlist.com, apartments.com, university-property-greensboro.com | Reynolds Place, Spring Garden Station, The Edge — prices and amenities |
| housing_choosing_tips.txt | hrl.uncg.edu, niche.com reviews | On vs off-campus decision guide, mold/noise red flags, neighborhood walkability |
| parking_permits.txt | parkingpermits.uncg.edu (2026–27) | Every permit type, eligibility rules, billing, common student mistakes |
| parking_transportation.txt | parking.uncg.edu/transportation/, uncg.edu/campus-life-resources/parking-transportation/ | GTA free buses, Spartan Chariot shuttles, carpool club, EV charging |
| parking_tickets_appeals.txt | parkingpermits.uncg.edu, student community knowledge | Citation reasons, 10-day appeal window, free evening lots, ParkMobile tips |
| advising_academic.txt | success.uncg.edu/advising-for-students/, spartancentral.uncg.edu/degree-planning/ | Degree Works how-to, catalog year, Schedule Hero, major change process |
| advising_student_resources.txt | spartancentral.uncg.edu/student-resources/ | Every key campus office with phone, location, and hours |
| advising_exploratory_firstyear.txt | studentsfirst.uncg.edu, newstudents.uncg.edu | SOAR orientation, undecided-major advising, registration window strategy |
| campus_survival_general.txt | uncg.edu/featured/five-ways-to-settle-into-life-at-the-g/, niche.com | General freshman tips, NAV1GATE guide, Tate Street, Greensboro overview |

---

## Chunking Strategy

- **Chunk size:** 400 characters max
- **Overlap:** 1 sentence carried from the end of the previous chunk into the start of the next
- **Split order:** Paragraph boundaries (`\n\n`) first, then sentence boundaries if a paragraph exceeds the cap

These documents are organized around clear paragraph breaks — each paragraph makes one point (a rule, a tip, a cost). Splitting on those natural breaks preserves coherent thoughts in each chunk. A flat character-count split would cut through bullet-point lists, separating the header ("PERMIT TYPES") from the permit names and leaving neither chunk useful on its own.

Chunks that are too small (around 100 characters) don't carry enough context for the embedding to distinguish one topic from another. Chunks that are too large blend multiple topics into one embedding, so a chunk covering meal plan prices, Flex rules, and cancellation policy all at once ends up representing none of them precisely and ranks too low for the right queries. The 400-character cap fits the natural paragraph length of this corpus, and the one-sentence overlap handles edge cases where a key fact ends one paragraph and its context begins the next.

**Sample chunks:**

**[1] Source: parking_permits.txt**
> You must be registered for fall 2026 classes to register for parking (unless your name comes up on a waitlist). PERMIT TYPES — COMMUTER: C Commuter: Available 24/7 in C spaces campus-wide. Most common for off-campus students. E Park & Ride/Evening: Valid after 3pm in C lots, plus the Park & Ride at 1720 W Gate City Blvd during operation. KE, ME, WE Evening Deck: Valid 2:30pm–7:30am in Walker, McIver, or Oakland decks. Also valid at Park & Ride.

**[2] Source: housing_off_campus.txt**
> Walking distance to campus. Features a pool (one of the only student complexes with one), study lounge, fully furnished apartments, private bathrooms, and spacious bedrooms. Pre-leasing for Fall 2026. Offers rent discounts for high academic performance and designated exam quiet hours during finals. Students from NC A&T, GTCC, Greensboro, Bennett, Guilford, and UNCG all live here.

**[3] Source: dining_meal_plans.txt**
> Spartan Eats — $2,662 per semester. For students in Tower Village, Lofts on Lee, or Spring Garden Apartments. 96 BLUE Spartan Meals (6/week) and 64 GOLD Spartan Meals (4/week). $550 Flex (expandable to $850). No unlimited Fountain View access.

**[4] Source: advising_academic.txt**
> WHY ADVISING MATTERS: Advising at UNCG is more than picking classes — it's about building a relationship with someone who knows your program requirements, can flag issues before they delay graduation, and can connect you to resources when you're struggling. Students who use advising regularly graduate faster and with fewer scheduling surprises.

**[5] Source: dining_fountain_view.txt**
> Fountain View (also called "the caf" by students) is the main all-you-can-eat dining hall on campus, located inside Moran Commons. It operates on a trayless dining model, which reduces food waste and conserves water and electricity.

---

## Embedding Model

- **Model:** `all-MiniLM-L6-v2` (sentence-transformers, runs locally — no API key, no rate limits)
- **Vector store:** ChromaDB (persistent local storage in `./chroma_db/`)

**Production tradeoffs:** For a production deployment, I would first consider accuracy on informal student language — this corpus uses abbreviations like "the caf," "Flex," and "GTA" that general-purpose models may not represent well. I would also look at context window length (`all-MiniLM-L6-v2` handles up to 256 tokens, fine for 400-character chunks but limiting for longer documents), cost per query (a local model costs nothing per call; OpenAI's `text-embedding-3-large` costs money at scale), and latency (API calls add network overhead that a local model avoids). A practical middle ground for a production system would be `all-mpnet-base-v2` — a free local model with meaningfully better accuracy than `all-MiniLM-L6-v2` at the cost of slightly slower encoding. Multilingual support would not be a priority for a UNCG-specific system.

---

## Retrieval Test Results

**Query 1:** What happens if I register for the wrong parking permit type?

Top chunks returned:
1. `parking_permits.txt` (distance: 0.33) — "Registering for the wrong type gets your permit CANCELED — and after cancellation, you can only register for whatever's still available at that time (which may not be what you want)."
2. `parking_tickets_appeals.txt` (distance: 0.41) — "PERMIT MISMATCH = CANCELED PERMIT + LIMITED OPTIONS. If you registered for the wrong permit type, the permit gets canceled. After cancellation, you can only register for whatever permit types are still available at that time — which may not include your preferred type. This is not reversible."

Why relevant: Both chunks directly address the consequence of a permit type mismatch. The first is from the permits guide and the second from the appeals guide — together they give a complete picture without redundancy.

---

**Query 2:** What meal plan do on-campus students get assigned by default and how much does it cost?

Top chunks returned:
1. `dining_meal_plans.txt` (distance: 0.35) — "You get ONE plan change, and only through the first Friday of classes..." (Flex rules chunk)
2. `housing_choosing_tips.txt` (distance: 0.37) — "On-campus traditional hall + All Access Blue meal plan: roughly $2,462/semester for meals alone..."
3. `dining_meal_plans.txt` (distance: 0.37) — Chunk about BLUE vs GOLD Spartan Meals distinction
4. `dining_meal_plans.txt` (distance: 0.37) — "All Access Silver — $2,207 per semester / Unlimited dining at Fountain View..."
5. `housing_choosing_tips.txt` (distance: 0.37) — On-campus vs off-campus cost comparison

Why relevant: The retrieval correctly surfaced the dining_meal_plans.txt document. The chunk containing the explicit "(DEFAULT)" label for All Access Blue ranked 4th rather than 1st, which contributed to the model's partially inaccurate response (see Failure Case below).

---

**Query 3:** How do I find who my academic advisor is at UNCG?

Top chunks returned:
1. `advising_academic.txt` (distance: 0.39) — "HOW TO FIND YOUR ADVISOR: Each school and college has its own advising center with professional advisors offering both scheduled appointments AND drop-in hours."
2. `advising_student_resources.txt` (distance: 0.45) — URO and Students First Office contact details
3. `advising_student_resources.txt` (distance: 0.47) — "UNCGenie: grades, account info, registration, degree works, advisor name"

Why relevant: The third chunk names UNCGenie as the specific tool for finding your advisor — the exact fact the question asks for. It ranked third rather than first because the query language ("find who my advisor is") semantically matched the broader advising overview in chunk 1 more closely than the specific UNCGenie reference.

---

## Grounded Generation

Grounding is enforced at two levels. First, the system prompt explicitly tells the model to answer only from the provided documents and to respond with "I don't have enough information in my sources to answer that." if the documents don't cover the question. Second, source attribution is appended programmatically from chunk metadata after the model responds — it is never left to the model to decide whether to include citations.

**Example response (grounded):**

> **Question:** How do I appeal a parking ticket at UNCG?
>
> **Answer:** To appeal a parking ticket at UNCG, you must file an appeal within 10 days of the citation date. Submit your appeal online through the parking portal at parkingpermits.uncg.edu. Valid appeal reasons include a permit being properly displayed but scanned incorrectly, a medical emergency during the violation period, or being a first-time offender for minor violations. Keep copies of any supporting documentation, such as medical notes or photos of your permit. For more information, contact Parking Operations & Campus Access Management at 336.334.5681 or parking@uncg.edu.
>
> **Sources:** parking_tickets_appeals.txt

**Out-of-scope query (refusal):**

> **Question:** Who is the best professor at UNCG for calculus?
>
> **Answer:** I don't have enough information in my sources to answer that.
>
> **Sources:** campus_survival_general.txt, advising_academic.txt, advising_exploratory_firstyear.txt, advising_student_resources.txt

---

## Query Interface

The interface is a Gradio web app (`python app.py`, opens at `http://localhost:7860`).

- **Input:** A free-text question typed into the "Your question" text box. Pressing Enter or clicking Ask submits the query.
- **Output:** Two side-by-side text areas — "Answer" (the grounded LLM response) and "Retrieved from" (the source filenames the answer drew from).

**Sample interaction:**

> **Question:** Is there free bus transportation for UNCG students, and how do I use it?
>
> **Answer:** Yes, there is free bus transportation for UNCG students. According to the documents, "UNCG students ride Greensboro Transit Authority (GTA) buses completely fare-free using their UMO code — just show your SpartanCard ID when boarding."
>
> **Retrieved from:**
> • parking_transportation.txt
> • campus_survival_general.txt

---

## Evaluation Report

| # | Question | Expected Answer | Retrieved From | System Response | Accuracy |
|---|----------|----------------|---------------|----------------|----------|
| 1 | What happens if I register for the wrong parking permit type? | Permit is canceled; can only register for whatever's left, non-reversible | parking_permits.txt, parking_tickets_appeals.txt | "If you register for the wrong parking permit type, the permit gets canceled. After cancellation, you can only register for whatever permit types are still available at that time — which may not include your preferred type. This is not reversible." | Accurate |
| 2 | Is there free bus transportation for UNCG students, and how do I use it? | Yes — GTA buses free with SpartanCard/UMO code; $1.50 without ID | parking_transportation.txt, campus_survival_general.txt | "UNCG students ride Greensboro Transit Authority (GTA) buses completely fare-free using their UMO code — just show your SpartanCard ID when boarding." | Accurate |
| 3 | What meal plan do on-campus residential students get assigned by default, and how much does it cost? | All Access Blue is the default at $2,462/semester | dining_meal_plans.txt, housing_choosing_tips.txt | "On-campus students in traditional residence halls are required to have an All Access plan, but the default plan is not explicitly stated." | Inaccurate |
| 4 | What do students say are the main problems with living in on-campus dorms at UNCG? | Mold, bugs, thin walls in older buildings (from Niche reviews) | housing_on_campus.txt, housing_choosing_tips.txt, campus_survival_general.txt | "According to the documents, common negatives about on-campus housing include 'housing maintenance issues in older buildings (mold, bugs, thin walls)'." | Accurate |
| 5 | How do I find out who my academic advisor is at UNCG? | Log into UNCGenie → Student Main Menu → advisor name is at the top of Degree Works | advising_academic.txt, advising_student_resources.txt | "You can find your advisor's name through UNCGenie. UNCGenie provides access to 'grades, account info, registration, degree works, advisor name'." | Partially accurate |

**Failure case analysis:**

Question 3 is the clearest failure. The expected answer — that All Access Blue is the default plan at $2,462/semester — is explicitly stated in `dining_meal_plans.txt` with the label "(DEFAULT for all residential students)." The retrieval correctly returned `dining_meal_plans.txt` in all five results, so this is not a retrieval failure. The problem is a chunking failure: the paragraph containing the "(DEFAULT)" label was split such that it ranked fourth in retrieval, behind chunks about Flex rules and the Silver plan. The model saw the Silver plan price ($2,207) in the highest-ranked chunk and the Blue plan price only in context from the housing document, where it appeared as a cost comparison rather than a plan definition. Without seeing the explicit "(DEFAULT)" label in a top-ranked chunk, the model hedged and said the default "is not explicitly stated" — despite the label being present in the corpus. A smaller chunk size or different split point would have kept the Blue plan's name, price, and default label together in one chunk and likely produced the correct answer.

---

## Spec Reflection

**How the spec helped:** Writing the chunking strategy section of `planning.md` before writing any code forced a concrete decision about paragraph-first splitting rather than flat character splitting. When I implemented `chunk.py`, I already knew the split order and could verify the output against a clear criterion — chunks should read as complete, standalone thoughts. Without that prior decision, I would have defaulted to the simpler fixed-length approach and likely discovered its problems only at the retrieval testing stage.

**Where implementation diverged:** The original spec planned for Reddit threads and Niche reviews as primary sources. In practice, Reddit blocks programmatic access entirely and Niche returns HTTP 403 for scraping. The implementation pivoted to official UNCG pages (parking portal, meal plan portal, HRL, advising pages) plus student-facing content from the UNCG Fandom wiki and a Change.org petition. The document character counts are larger than initially estimated, which is why the corpus produced 133 chunks rather than the 50–100 the spec anticipated.

---

## AI Tool Usage

**Instance 1 — Generating the ingestion and chunking pipeline:**
- What I asked: I gave the AI the Documents section of my planning.md (listing the 14 source files and their content types) and my Chunking Strategy section (paragraph-first split, 400-char cap, 1-sentence overlap), then asked it to implement `ingest.py` and `chunk.py` that matched those specifications.
- What it produced: `ingest.py` with a regex-based cleaner targeting navigation artifacts (share/reply/permalink patterns) and `chunk.py` with paragraph splitting and sentence-level fallback.
- What I changed: The initial `ingest.py` used a more aggressive regex that was stripping content lines that contained words like "report" (which appeared in legitimate content about financial aid and parking appeals). I narrowed the skip pattern to match only at the start of a line.

**Instance 2 — Fixing the `encode()` API incompatibility:**
- What I asked: After running `embed.py` and getting a `ValueError` about `convert_to_list` being an unrecognized keyword argument, I asked the AI to identify the issue and fix it for the installed version of sentence-transformers (v5.5.1).
- What it produced: Changed `model.encode(..., convert_to_list=True)` to `model.encode(...).tolist()` in both `embed.py` and `retrieve.py`.
- What I changed: Nothing — the fix was correct and the pipeline ran cleanly after applying it.

---

## Setup

```bash
git clone https://github.com/darylcarter2006/unofficial-guide.git
cd unofficial-guide
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your GROQ_API_KEY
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
python retrieve.py "Is Chick-fil-A always crowded at the EUC?"
```

**Test end-to-end from the command line:**
```bash
python query.py "What meal plan do residential students get by default?"
```
