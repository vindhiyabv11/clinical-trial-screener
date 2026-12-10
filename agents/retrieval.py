from llm import ask_structured
from prompts import PUBMED_QUERY_SYSTEM
from state import PubMedQuery
from tools.pubmed import search_pubmed
from tools.rag import search_rag
from tools.retry import ScreenerError


def retrieve_node(state: dict) -> dict:
    """Agent 1: live PubMed search + RAG over the synthetic abstracts. Keeps full text, IDs and URLs."""
    question, notes = state["question"], []
    synthetic_only = "synthetic" in question.lower()

    real, pubmed_query = [], "(skipped)"
    if synthetic_only:
        notes.append("Live PubMed search skipped: the question asks about the synthetic dataset only.")
    else:
        pubmed_query = question
        try:
            pubmed_query = ask_structured(PubMedQuery, PUBMED_QUERY_SYSTEM, question).query
        except ScreenerError as exc:
            notes.append(f"PubMed query generation failed, raw question used instead ({exc}).")
        try:
            real = search_pubmed(pubmed_query)
            if not real:
                notes.append("PubMed returned 0 records for this query.")
        except ScreenerError as exc:
            notes.append(f"Live PubMed search failed: {exc}")

    try:
        synthetic = search_rag(question)
        if not synthetic:
            notes.append("No synthetic abstracts matched the question.")
    except Exception as exc:  # noqa: BLE001
        synthetic = []
        notes.append(f"Synthetic RAG retrieval failed: {type(exc).__name__}")

    return {"records": synthetic + real, "pubmed_query": pubmed_query, "search_errors": notes}