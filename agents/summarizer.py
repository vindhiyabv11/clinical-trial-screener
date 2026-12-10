import json

import config
from llm import ask_structured
from prompts import SUMMARIZER_SYSTEM
from state import Summary
from tools.retry import ScreenerError


def summarize_node(state: dict) -> dict:
    """Agent 3: study details + cited synthesis for INCLUDED studies only."""
    by_id = {r["record_id"]: r for r in state.get("records", [])}
    included = [by_id[d["record_id"]] for d in state.get("decisions", []) if d["decision"] == "Include"]
    count = state.get("draft_count", 0) + 1

    if not included:
        s = Summary(studies=[], synthetic_synthesis="No eligible studies.", real_synthesis="No eligible studies.",
                    limitations="No study met all screening rules.")
        return {"summary": s.model_dump(), "draft_count": count}

    sources = "\n\n".join(
        f"<source id=\"{r['record_id']}\" type=\"{r['source_type']}\">\nTitle: {r['title']} ({r['year']})\n"
        f"Abstract: {r['abstract']}\n</source>" for r in included)
    user = f"Research question: {state['question']}\n\n{sources}"

    feedback = []
    critic = state.get("critic_verdict") or {}
    if critic and not critic.get("approved", True):
        feedback.append("Reviewer issues to fix: " + "; ".join(critic.get("issues", [])) +
                        f". Instructions: {critic.get('revision_instructions', '')}")
    if state.get("human_feedback"):
        feedback.append(f"Requested by the human reviewer: {state['human_feedback']}")
    if feedback and state.get("summary"):
        user += "\n\nPrevious draft:\n" + json.dumps(state["summary"]) + "\n\n" + "\n".join(feedback)

    try:
        summary = ask_structured(Summary, SUMMARIZER_SYSTEM, user, strong=True)
    except ScreenerError as exc:
        summary = Summary(studies=[], synthetic_synthesis="Summary unavailable.", real_synthesis="Summary unavailable.",
                          limitations=f"The summarizer failed: {exc}")
    return {"summary": summary.model_dump(), "draft_count": count}


def _cell(text, limit=160) -> str:
    t = str(text or "").replace("|", "/").replace("\n", " ").strip()
    return t if len(t) <= limit else t[:limit] + "..."


def _evidence_table(studies: list[dict]) -> list[str]:
    if not studies:
        return ["_No eligible studies._", ""]
    keys = ["record_id", "population", "intervention_and_comparator", "sample_size", "outcome", "result_as_reported"]
    rows = ["| ID | Population | Intervention / comparator | Sample size | Outcome | Result as reported |",
            "|---|---|---|---|---|---|"]
    rows += ["| " + " | ".join(_cell(s.get(k), 220) for k in keys) + " |" for s in studies]
    return rows + [""]


def build_report(state: dict) -> str:
    """Plain deterministic formatting, so the human approves exactly what is sent."""
    decisions, summary = state.get("decisions", []), state.get("summary") or {}
    verdict = state.get("critic_verdict") or {}
    kind = {d["record_id"]: d["source_type"] for d in decisions}
    studies = summary.get("studies", [])
    syn = [s for s in studies if kind.get(s["record_id"]) == "synthetic"]
    real = [s for s in studies if kind.get(s["record_id"]) == "pubmed"]

    L = ["# Evidence screening report", "",
         f"**Question:** {state.get('question', '')}",
         f"**Search date:** {state.get('search_date', '')}  |  **'Recent' means:** published {config.MIN_YEAR} or later",
         f"**PubMed query used:** `{state.get('pubmed_query', '')}`", "",
         "> Synthetic records are fictional test fixtures, not medical evidence. This is not medical advice.", "",
         "## Screening decisions", "",
         "| ID | Source | Year | Title | Decision | Failed rule / missing detail | Reason | Supporting text |",
         "|---|---|---|---|---|---|---|---|"]
    for d in decisions:
        flag = d["failed_rule"] or ", ".join(d["missing_details"])
        src = "Synthetic" if d["source_type"] == "synthetic" else "PubMed (real)"
        link = d["record_id"] if not d["url"] else f"[{d['record_id']}]({d['url']})"
        L.append(f"| {link} | {src} | {d['year'] or '?'} | {_cell(d['title'], 110)} | **{d['decision']}** | {_cell(flag)} | "
                 f"{_cell(d['reason'])} | {_cell(d['quote'])} |")
    if not decisions:
        L.append("| _no records retrieved_ | | | | | | |")

    L += ["", "## Evidence table: synthetic fixtures (fictional)", ""] + _evidence_table(syn)
    L += ["## Evidence table: live PubMed (real)", ""] + _evidence_table(real)
    L += ["## Plain-language synthesis", "",
          f"**Synthetic fixtures (fictional):** {summary.get('synthetic_synthesis', 'n/a')}", "",
          f"**Live PubMed (real):** {summary.get('real_synthesis', 'n/a')}", "",
          "## Limitations and missing evidence", "", f"- {summary.get('limitations', 'n/a')}"]
    L += [f"- {n}" for n in state.get("search_errors", [])]
    L += [f"- Critic note: {n}" for n in verdict.get("notes", [])]
    if verdict and not verdict.get("approved", True):
        L += ["- **Unresolved critic issues after the revision limit:**"] + [f"  - {i}" for i in verdict.get("issues", [])]
    return "\n".join(L)