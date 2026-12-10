import json
import re

from llm import ask_structured
from prompts import CRITIC_SYSTEM
from state import CriticVerdict
from tools.retry import ScreenerError

SYN, PM = re.compile(r"SYN\d{3}"), re.compile(r"PMID:\d+")
OVERCLAIM = ("proven", "proves", "definitely", "clearly shows", "cures")


def deterministic_checks(summary: dict, decisions: list[dict]) -> list[str]:
    """Cheap rule-based checks run before spending an LLM call."""
    included = {d["record_id"]: d["source_type"] for d in decisions if d["decision"] == "Include"}
    detail_ids = {s["record_id"] for s in summary.get("studies", [])}
    syn_text, real_text = summary.get("synthetic_synthesis", ""), summary.get("real_synthesis", "")
    issues = []

    issues += [f"Included study {i} has no evidence-table row." for i in included if i not in detail_ids]
    issues += [f"{i} is in the evidence table but was not Included." for i in detail_ids - set(included)]
    for text, wanted, label in ((syn_text, "synthetic", "synthetic"), (real_text, "pubmed", "real")):
        cited = set(SYN.findall(text) + PM.findall(text))
        issues += [f"The {label} synthesis cites {c}, which is not an included {label} record." for c in cited
                   if included.get(c) != wanted]
        if wanted in included.values() and not cited:
            issues.append(f"The {label} synthesis has no citations.")
    issues += [f"Overclaiming wording: '{w}'." for w in OVERCLAIM if w in (syn_text + real_text).lower()]
    return issues


def critic_node(state: dict) -> dict:
    """Agent 4: finds unsupported claims / contradictions / missing context and requests a revision."""
    summary, decisions = state.get("summary") or {}, state.get("decisions", [])
    by_id = {r["record_id"]: r for r in state.get("records", [])}
    included = [by_id[d["record_id"]] for d in decisions if d["decision"] == "Include"]

    issues, instructions, notes = deterministic_checks(summary, decisions), "", []
    if not issues and included:
        sources = "\n\n".join(f"<source id=\"{r['record_id']}\">\n{r['abstract']}\n</source>" for r in included)
        user = f"Research question: {state['question']}\n\n{sources}\n\nSummary to review:\n{json.dumps(summary)}"
        try:
            v = ask_structured(CriticVerdict, CRITIC_SYSTEM, user, strong=True)
            if not v.approved:
                issues, instructions = v.issues or ["Reviewer rejected the draft."], v.revision_instructions
        except ScreenerError as exc:
            notes.append(f"LLM critic unavailable ({exc}); only rule-based checks were applied.")

    return {"critic_verdict": {"approved": not issues, "issues": issues, "notes": notes,
                               "revision_instructions": instructions or "; ".join(issues)}}