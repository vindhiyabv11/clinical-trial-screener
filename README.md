# Clinical Trial Literature Screener (LangGraph multi-agent)

Screens clinical literature, then emails a summary **only after human approval**.
Live PubMed search plus RAG over 8 synthetic abstracts, with synthetic and real findings kept separate.
The synthetic records are fictional test fixtures, not medical evidence. This is not medical advice.

## Setup
1. Install [uv](https://docs.astral.sh/uv/) and run `uv sync`.
2. Copy `.env.example` to `.env` and fill in:
   - `GOOGLE_API_KEY` (free key from Google AI Studio)
   - `GEMINI_MODEL`, `GEMINI_MODEL_STRONG`, `LLM_MIN_INTERVAL`
   - `NCBI_EMAIL` (your email; `NCBI_API_KEY` is optional)
   - `LANGSMITH_TRACING`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`
3. Put `synthetic_clinical_abstracts.json` in `data/`.
4. Gmail: in Google Cloud, enable the Gmail API, configure the OAuth consent screen (External), add your Gmail as a test user, create a **Desktop app** OAuth client, and save the JSON as `secrets/credentials.json`. The first approved send opens a browser and creates `secrets/token.json` (scope: `gmail.send` only).
5. Run the app: `uv run streamlit run app.py`
6. Run the tests (no API key or internet needed): `uv run pytest -v`

`.env`, `secrets/` and `storage/` are git-ignored and must not be submitted.

## Architecture

```mermaid
flowchart TD
    U([User: question + recipient]) --> V[validate]
    V -->|invalid input| E1([Stop: show errors])
    V -->|valid| R[retrieve<br/>Agent 1: Retrieval]
    R --> EL[eligibility<br/>Agent 2: Eligibility]
    EL --> S[summarize<br/>Agent 3: Summarizer]
    S --> C[critic<br/>Agent 4: Critic]
    C -->|issues and fewer than 2 revisions used| S
    C -->|approved, or revision limit reached| H[human_review<br/>interrupt: pause]
    H -->|Approve| SEND[send<br/>Gmail function]
    H -->|Request changes| S
    H -->|Reject| E2([End: nothing sent])
    SEND --> E3([End: SENT / FAILED / UNCERTAIN])

    R -.-> PM[(PubMed E-utilities)]
    R -.-> FA[(FAISS + sentence-transformers<br/>8 synthetic abstracts)]
    S -.-> LLM{{Gemini}}
    EL -.-> LLM
    C -.-> LLM
    R -.-> LLM
    SEND -.-> GM[(Gmail API, gmail.send)]
```

### Components

| Node | Type | What it does |
|---|---|---|
| `validate` | function | Checks the question length and the recipient email. Stops on bad input. |
| `retrieve` | Agent 1 | LLM builds a PubMed query. Live PubMed search plus FAISS search over the synthetic abstracts. Keeps IDs, text and URLs. Skips PubMed if the question is synthetic-only. |
| `eligibility` | Agent 2 | LLM extracts facts per record. Code applies the rules and returns Include, Exclude or Needs review with the failed rule and a supporting quote. |
| `summarize` | Agent 3 | Study details and a cited synthesis for Included studies only. Synthetic and real findings are kept in separate fields. |
| `critic` | Agent 4 | Rule-based checks, then an LLM review. Sends the draft back to `summarize` (max 2 revisions), then discloses unresolved issues. |
| `human_review` | orchestrator | Pauses with `interrupt()`. Shows recipient, subject, report and critic issues. Approve, Reject or Request changes. |
| `send` | function | Checks the approval hash, blocks duplicates, sends via Gmail, logs the status. |

### Routing and stopping rules
- **Invalid input:** ends immediately, no agent runs.
- **Critic:** loops back to `summarize` at most 2 times. After that the report goes to the human with the unresolved issues listed.
- **Request changes:** goes back to `summarize` (max 3 rounds) and needs a fresh approval, including after a recipient change.
- **Reject:** ends and nothing is sent.
- **Approve:** the content hash must match the approved version, and a duplicate or uncertain result is never re-sent automatically.
- **Retries:** only transient errors (timeouts, 429, 5xx) are retried with backoff, up to 4 attempts.

### Agent details
- **Orchestrator (LangGraph):** conditional routing, bounded critic revisions, `interrupt()` for human review, in-memory checkpointer.
- **Retrieval agent:** LLM turns the question into a PubMed query; PubMed E-utilities for live search; sentence-transformers (`all-MiniLM-L6-v2`) + FAISS for the synthetic abstracts. Keeps IDs, text and URLs. PubMed is skipped when the question is about the synthetic dataset only (disclosed in the report).
- **Eligibility agent:** the LLM only **extracts facts** (design, sample size, population/treatment/outcome match, an exact supporting quote). The screening rules run in **code**, so decisions are consistent and explainable.
- **Summarizer agent:** study details and a cited synthesis for **Included** studies only. Synthetic and real syntheses are separate fields.
- **Critic agent:** rule-based checks first (citations, overclaiming words, table/decision mismatch), then an LLM review. Requests a bounded revision; unresolved issues are shown to the human and put in the report.
- **Send:** a normal function (`tools/gmail.py`), not an agent.

## Citation verification
I opened three PubMed records and compared them with the report.
- PMID:26378978 (Included): the title, year (2015), sample size (7020) and primary outcome numbers (490/4687 vs 282/2333, HR 0.86, 95% CI 0.74 to 0.99) match the abstract.
- PMID:28759403 (Excluded): the abstract confirms the participants were obese children, so excluding it on the population rule is correct.
- PMID:42396722 (Included in an earlier Q3 run): the abstract confirms 60 participants and outcomes of reactive hyperaemia index and carotid intima-media thickness (surrogate markers, not cardiovascular events). It should have been Excluded under the outcome rule, so this is a false Include that the human review step is meant to catch.

Screenshots: `docs/screenshots/18_citation_check_1.png`, `18_citation_check_2.png`, `18_citation_check_3.png`.

## Screening rules (assessment rules, not a clinical guideline)
- **Include:** human randomised trial; published 2015 or later; total sample size greater than 50; population, treatment and outcome match the question.
- **Exclude** (failed rule stated): animal study, non-randomised, before 2015, 50 or fewer participants, out of scope.
- **Needs review:** a required detail is missing or unclear and no definite exclusion applies. The missing detail is shown.
- "Recent" means published 2015 or later. If a question names no treatment or outcome, metformin and cardiovascular outcomes are assumed.

## Human review and delivery
- Review shows recipient, subject, full report and any unresolved critic issues. Approve, Reject, or Request changes.
- Approving sends **exactly** the approved text. A SHA-256 hash of recipient + subject + body is checked before sending, so any change needs a new approval.
- Duplicate protection: the same hash is never sent twice. An uncertain Gmail result (timeout or 5xx) is marked `UNCERTAIN` and is **not** re-sent automatically.
- Approval and delivery events are recorded in `storage/audit_log.jsonl` and `storage/delivery_status.json`.

## Reliability
- Input validation; timeouts; bounded retries with exponential backoff **only** for transient errors. Invalid requests and bad credentials fail fast.
- A failed LLM call for one record becomes "Needs review", never a guess.
- A PubMed failure is disclosed in the report, and the synthetic part still completes.
- Retrieved text is wrapped in `<source>` tags and treated as evidence, not instructions.
- Free-tier handling: requests are spaced by `LLM_MIN_INTERVAL`.

## Evaluation
See `docs/evaluation.md` (scenario, expected, actual, lesson, evidence) and `docs/screenshots/`. Cited answers are in `docs/sample_answers.md`.

Screenshots 09 to 11 (reject, approve, delivery log) use the **same question** (empagliflozin cardiovascular outcomes). I ran it twice: the first run was rejected (nothing sent, `rejected` logged) and a fresh second run was approved and delivered once. The audit log is cumulative, so it shows both events. Live search and LLM output vary between runs, so the two runs' wording differs slightly. The emailed text is the version shown at approval, enforced by the hash.
Screenshots 03 and 04 were taken before the Title column was added to the report table; their content (decisions, evidence, synthesis) is unchanged. Screenshot 05 shows the current format.

## Prompts and retrieval choices
- **Prompts** are in `prompts.py`, one per agent. Retrieved text is wrapped in `<source>` tags and the system prompt says it is evidence, never instructions. The eligibility prompt only extracts facts (design, sample size, population/treatment/outcome match, quote); the rules run in code.
- **Synthetic records:** sentence-transformers `all-MiniLM-L6-v2` + FAISS (cosine similarity). With only 8 records, all are retrieved and the Eligibility agent screens them. A similarity cutoff had silently dropped SYN001.
- **Live search:** the LLM turns the question into a PubMed query (MeSH + title/abstract + randomised-trial filter), limited to 2015 onward. PubMed is skipped for synthetic-only questions.
- **Stopping:** critic revisions max 2, human change rounds max 3, retries max 4 with backoff.

## Design rationale and alternative considered
- **Rules in code, extraction in the LLM.** This gives consistent, explainable decisions and resists prompt injection.
- **LangGraph** gives routing, the revision loop and the approval pause (`interrupt`) with little code.
- **Alternative considered:** having the LLM make the Include/Exclude decision directly. It was simpler, but run-to-run variation (e.g. SYN006's design mislabelled) showed why the rules belong in code.

## Failure investigated
Q2 ("Which synthetic studies qualify?") first returned a real canagliflozin trial (CREDENCE) as Included, because a generic PubMed query was built for a synthetic-only question. The Critic flagged the missing citation, and the report disclosed it. Fixes: skip PubMed for synthetic-only questions, retrieve all synthetic records (a similarity cutoff had dropped SYN001), and check numeric rules before the LLM-labelled design. (The screenshot of the first failed run was not kept; see docs/screenshots/04_q2_report.png for the corrected run.)

## Improvement after testing
The single "matches question" check let through a paediatric study (PMID:28759403) and a drug-comparison trial (PMID:36129997). I split it into **population, treatment and outcome** checks with explicit definitions (children are not adults; background therapy is not the tested treatment; biomarkers are not cardiovascular outcomes). Both papers are now Excluded with the failed rule stated.

## Limitations
- Screening uses **abstracts only**; full texts can change a decision.
- The LLM can still misread an abstract, and results vary slightly between runs. Supporting quotes are checked against the abstract, but this is not a guarantee.
- Free-tier quotas make a live run slow (about 2 minutes for ~20 records), and rate limits can turn a record into "Needs review".
- The Critic's revision loop was verified by unit test and by one live flag, not by a forced bad draft.
- Two Included papers can come from the same trial cohort (secondary analyses); the report may count them as separate studies.
- The checkpointer is in memory, so restarting the app loses a pending review.
- Handled failures appear as successful traces in LangSmith; the error text is in the trace data.
- Optional stretch goal (Claude Skill + PubMed connector) was not attempted.
- Borderline papers (metformin as comparator, surrogate outcomes) can be wrongly Included; the human review step is the safeguard (for example PMID:42396722 in an earlier 2026-12-10 Q3 run).

## AI disclosure
This project was built with AI coding assistance (Claude), which helped design the architecture and write the code. I ran, tested and debugged it, and reviewed the results.
