from datetime import date

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

import config
from agents.critic import critic_node
from agents.eligibility import eligibility_node
from agents.retrieval import retrieve_node
from agents.summarizer import build_report, summarize_node
from state import EMAIL_RE, GraphState, validate_input
from tools.gmail import content_hash, log_event, send_email


def validate_node(state: dict) -> dict:
    problems = validate_input(state.get("question", ""), state.get("recipient", ""))
    if problems:
        return {"status": "invalid_input", "errors": problems}
    return {"status": "running", "search_date": date.today().isoformat(), "draft_count": 0,
            "human_rounds": 0, "errors": [], "human_feedback": ""}


def human_review_node(state: dict) -> dict:
    """Pauses the graph. Nothing is sent from here; sending happens in send_node after approval."""
    report = build_report(state)
    subject = state.get("subject") or ("Evidence screening: " + state["question"].replace("\n", " ")[:80])
    verdict = state.get("critic_verdict") or {}
    decision = interrupt({"recipient": state["recipient"], "subject": subject, "body": report,
                          "critic_issues": [] if verdict.get("approved", True) else verdict.get("issues", [])})

    action = decision.get("action")
    base = {"report": report, "subject": subject}
    if action == "approve":
        h = content_hash(state["recipient"], subject, report)
        log_event("approved", hash=h, recipient=state["recipient"])
        return {**base, "human_action": "approve", "approved_hash": h}
    if action == "reject":
        log_event("rejected", recipient=state["recipient"])
        return {**base, "human_action": "reject", "status": "rejected"}

    # "changes": the recipient and/or the content changed, so approval is required again
    new_recipient = (decision.get("recipient") or state["recipient"]).strip()
    if not EMAIL_RE.match(new_recipient):
        new_recipient = state["recipient"]
    feedback = (decision.get("feedback") or "").strip()
    rounds = state.get("human_rounds", 0) + 1
    log_event("changes_requested", round=rounds, recipient_changed=new_recipient != state["recipient"])
    if feedback and rounds > config.MAX_HUMAN_ROUNDS:
        return {**base, "human_action": "stop", "status": "stopped"}
    return {**base, "human_action": "changes", "recipient": new_recipient, "human_feedback": feedback,
            "human_rounds": rounds, "draft_count": 0}


def send_node(state: dict) -> dict:
    # Only the exact approved version may be sent
    if content_hash(state["recipient"], state["subject"], state["report"]) != state.get("approved_hash"):
        log_event("send_blocked_hash_mismatch")
        return {"status": "blocked", "delivery": {"status": "BLOCKED", "detail": "Content differs from the approved version."}}
    result = send_email(state["recipient"], state["subject"], state["report"], state["approved_hash"])
    return {"delivery": result, "status": result["status"]}


# ---- routing ---------------------------------------------------------------
def route_after_validate(s):
    return "end" if s.get("status") == "invalid_input" else "retrieve"


def route_after_critic(s):
    ok = (s.get("critic_verdict") or {}).get("approved", True)
    return "human_review" if ok or s.get("draft_count", 0) > config.MAX_CRITIC_REVISIONS else "summarize"


def route_after_human(s):
    a = s.get("human_action")
    if a == "approve":
        return "send"
    if a == "changes":
        return "summarize" if s.get("human_feedback") else "human_review"
    return "end"


def build_graph():
    g = StateGraph(GraphState)
    g.add_node("validate", validate_node)
    g.add_node("retrieve", retrieve_node)
    g.add_node("eligibility", eligibility_node)
    g.add_node("summarize", summarize_node)
    g.add_node("critic", critic_node)
    g.add_node("human_review", human_review_node)
    g.add_node("send", send_node)

    g.add_edge(START, "validate")
    g.add_conditional_edges("validate", route_after_validate, {"retrieve": "retrieve", "end": END})
    g.add_edge("retrieve", "eligibility")
    g.add_edge("eligibility", "summarize")
    g.add_edge("summarize", "critic")
    g.add_conditional_edges("critic", route_after_critic, {"summarize": "summarize", "human_review": "human_review"})
    g.add_conditional_edges("human_review", route_after_human,
                            {"send": "send", "summarize": "summarize", "human_review": "human_review", "end": END})
    g.add_edge("send", END)
    return g.compile(checkpointer=MemorySaver())