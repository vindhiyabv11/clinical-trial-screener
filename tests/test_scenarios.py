import pytest
from langgraph.types import Command

import config
import graph as G
from agents.critic import deterministic_checks
from agents.eligibility import apply_rules
from state import ExtractedFacts, validate_input
from tools import gmail
from tools.retry import InvalidRequestError, TransientError, with_retry


def rec(year=2020):
    return {"record_id": "X", "source_type": "synthetic", "title": "t", "year": year, "abstract": "a", "url": None}


def facts(design="randomised_trial", n=100, match="yes"):
    return ExtractedFacts(design=design, total_sample_size=n,
                          population_match=match, treatment_match=match, outcome_match=match)


@pytest.mark.parametrize("r,f,expected", [
    (rec(2021), facts(n=240), "Include"),
    (rec(2014), facts(n=180), "Exclude"),                    # before 2015
    (rec(2023), facts(n=50), "Exclude"),                     # exactly 50
    (rec(2023), facts(n=51), "Include"),
    (rec(2020), facts(design="animal_or_lab", n=80), "Exclude"),
    (rec(2024), facts(design="non_randomised", n=600), "Exclude"),
    (rec(2021), facts(n=None), "Needs review"),
    (rec(2017), facts(n=160, match="no"), "Exclude"),        # e.g. children / wrong treatment
    (rec(2021), facts(n=100, match="unclear"), "Needs review"),              # sample size missing
])

def test_rules(r, f, expected):
    assert apply_rules(r, f)["decision"] == expected


def test_input_validation():
    assert validate_input("metformin and heart outcomes in adults with T2D", "me@gmail.com") == []
    assert validate_input("hi", "me@gmail.com")
    assert validate_input("metformin and heart outcomes in adults with T2D", "not-an-email")


def test_retry_then_success(monkeypatch):
    monkeypatch.setattr(config, "BACKOFF_BASE", 0)
    calls = {"n": 0}

    @with_retry
    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise TransientError("temporary")
        return "ok"

    assert flaky() == "ok" and calls["n"] == 3


def test_retry_exhausted_and_no_retry_on_invalid(monkeypatch):
    monkeypatch.setattr(config, "BACKOFF_BASE", 0)
    calls = {"n": 0}

    @with_retry
    def always_down():
        calls["n"] += 1
        raise TransientError("down")

    with pytest.raises(TransientError):
        always_down()
    assert calls["n"] == config.MAX_RETRIES

    calls["n"] = 0

    @with_retry
    def bad():
        calls["n"] += 1
        raise InvalidRequestError("bad")

    with pytest.raises(InvalidRequestError):
        bad()
    assert calls["n"] == 1


def test_critic_catches_wrong_citation():
    decisions = [{"record_id": "SYN001", "source_type": "synthetic", "decision": "Include"}]
    summary = {"studies": [{"record_id": "SYN001"}],
               "synthetic_synthesis": "Metformin is proven to help [SYN004].", "real_synthesis": "No eligible studies."}
    issues = deterministic_checks(summary, decisions)
    assert any("SYN004" in i for i in issues) and any("proven" in i for i in issues)


def test_duplicate_send_blocked(monkeypatch, tmp_path):
    monkeypatch.setattr(gmail, "STATUS_FILE", tmp_path / "status.json")
    monkeypatch.setattr(gmail, "LOG_FILE", tmp_path / "log.jsonl")
    gmail._set_status("abc", "UNCERTAIN")
    assert gmail.send_email("a@b.com", "s", "b", "abc")["status"] == "BLOCKED_DUPLICATE"


def _stub_graph(monkeypatch, sends):
    monkeypatch.setattr(G, "validate_node", lambda s: {"status": "running", "search_date": "2026-01-01",
                                                      "draft_count": 0, "human_rounds": 0, "human_feedback": ""})
    monkeypatch.setattr(G, "retrieve_node", lambda s: {"records": [], "search_errors": [], "pubmed_query": "q"})
    monkeypatch.setattr(G, "eligibility_node", lambda s: {"decisions": []})
    monkeypatch.setattr(G, "summarize_node", lambda s: {
        "summary": {"studies": [], "synthetic_synthesis": "none", "real_synthesis": "none", "limitations": "x"},
        "draft_count": 1})
    monkeypatch.setattr(G, "critic_node", lambda s: {"critic_verdict": {"approved": True, "issues": [], "notes": []}})
    monkeypatch.setattr(G, "send_email", lambda *a, **k: sends.append(a) or {"status": "SENT", "detail": "ok"})
    monkeypatch.setattr(G, "log_event", lambda *a, **k: None)
    return G.build_graph()


START = {"question": "metformin and cardiovascular outcomes in type 2 diabetes", "recipient": "me@gmail.com"}


def test_reject_sends_nothing(monkeypatch):
    sends = []
    g = _stub_graph(monkeypatch, sends)
    cfg = {"configurable": {"thread_id": "t1"}}
    g.invoke(START, cfg)
    g.invoke(Command(resume={"action": "reject"}), cfg)
    assert sends == []


def test_approve_sends_once(monkeypatch):
    sends = []
    g = _stub_graph(monkeypatch, sends)
    cfg = {"configurable": {"thread_id": "t2"}}
    g.invoke(START, cfg)
    g.invoke(Command(resume={"action": "approve"}), cfg)
    assert len(sends) == 1


    