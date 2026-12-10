import config
from llm import ask_structured
from prompts import ELIGIBILITY_SYSTEM
from state import ExtractedFacts
from tools.retry import ScreenerError


def _decision(rec, decision, rule="", reason="", missing=None, quote=""):
    return {
        "record_id": rec["record_id"], "source_type": rec["source_type"], "title": rec["title"],
        "year": rec.get("year"), "url": rec.get("url"), "decision": decision, "failed_rule": rule,
        "reason": reason, "missing_details": missing or [], "quote": quote,
    }


MATCH_CHECKS = (("population_match", "Population matches question"),
                ("treatment_match", "Tested treatment matches question"),
                ("outcome_match", "Outcome matches question"))


def apply_rules(rec: dict, f: ExtractedFacts) -> dict:
    """Screening rules are applied by CODE (consistent, explainable); the LLM only extracts facts."""
    year = rec.get("year")
    quote = f.supporting_quote if f.supporting_quote and f.supporting_quote in rec["abstract"] else ""

    # Definite exclusions: check the numeric rules first, they are the most reliable
    if f.total_sample_size is not None and f.total_sample_size <= config.MIN_SAMPLE:
        return _decision(rec, "Exclude", f"Sample size > {config.MIN_SAMPLE}",
                         f"Total sample size is {f.total_sample_size}.", quote=quote)
    if year is not None and year < config.MIN_YEAR:
        return _decision(rec, "Exclude", f"Published {config.MIN_YEAR} or later", f"Published in {year}.", quote=quote)
    if f.design == "animal_or_lab":
        return _decision(rec, "Exclude", "Human participants", "Animal/laboratory study.", quote=quote)
    if f.design in ("non_randomised", "review_or_other"):
        return _decision(rec, "Exclude", "Randomised trial", "Not a human randomised trial.", quote=quote)
    for field, label in MATCH_CHECKS:
        if getattr(f, field) == "no":
            return _decision(rec, "Exclude", label, f.match_note or f"Fails rule: {label.lower()}.", quote=quote)

    # Missing details -> needs review (never guess)
    missing = []
    if f.design == "unclear":
        missing.append("study design")
    if year is None:
        missing.append("publication year")
    if f.total_sample_size is None:
        missing.append("total sample size")
    missing += [label.lower() for field, label in MATCH_CHECKS if getattr(f, field) == "unclear"]
    if missing:
            return _decision(rec, "Needs review", reason="Required detail missing or unclear.",
                     missing=missing, quote=quote)

    return _decision(rec, "Include", reason="Meets all screening rules.", quote=quote)


def eligibility_node(state: dict) -> dict:
    """Agent 2: extract facts with the LLM, apply rules in code, explain every decision."""
    decisions = []
    for rec in state.get("records", []):
        if not rec["abstract"].strip():
            decisions.append(_decision(rec, "Needs review", reason="No abstract available.", missing=["abstract"]))
            continue
        user = (f"Research question: {state['question']}\n\n<source id=\"{rec['record_id']}\">\n"
                f"Title: {rec['title']}\nYear: {rec.get('year')}\n"
                f"Publication types: {', '.join(rec.get('publication_types') or []) or 'not given'}\n"
                f"Abstract: {rec['abstract']}\n</source>")
        try:
            facts = ask_structured(ExtractedFacts, ELIGIBILITY_SYSTEM, user)
            decisions.append(apply_rules(rec, facts))
        except ScreenerError as exc:
            decisions.append(_decision(rec, "Needs review", reason=f"Automated screening failed ({exc}).",
                                       missing=["automated screening result"]))
    return {"decisions": decisions}