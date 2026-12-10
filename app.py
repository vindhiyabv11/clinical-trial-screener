import uuid

import streamlit as st

import config  # keep first: loads .env before LangSmith/LangChain are imported
from langgraph.types import Command

from graph import build_graph
from tools.gmail import LOG_FILE

st.set_page_config(page_title="Clinical Trial Screener", layout="wide")
st.title("Clinical Trial Literature Screener")
st.caption("Fictional synthetic records are test fixtures, not medical evidence. Not medical advice.")


@st.cache_resource
def get_graph():
    return build_graph()


graph = get_graph()
SAMPLES = [
    "What do the eligible synthetic trials report about metformin and cardiovascular outcomes?",
    "Which synthetic studies qualify under the screening rules?",
    "Which recent PubMed trials investigate metformin and cardiovascular outcomes in adults with type 2 diabetes?",
]

with st.sidebar:
    pick = st.selectbox("Sample questions", [""] + SAMPLES)
    question = st.text_area("Research question", value=pick, height=120)
    recipient = st.text_input("Recipient (your Gmail test account)")
    if st.button("Run screening", type="primary"):
        st.session_state["thread_id"] = str(uuid.uuid4())
        cfg = {"configurable": {"thread_id": st.session_state["thread_id"]}}
        with st.spinner("Agents are working (search, screen, summarise, critique)..."):
            graph.invoke({"question": question, "recipient": recipient}, cfg)
        st.rerun()

tid = st.session_state.get("thread_id")
if tid:
    cfg = {"configurable": {"thread_id": tid}}
    snap = graph.get_state(cfg)
    values = snap.values
    pending = next((t.interrupts[0].value for t in snap.tasks if t.interrupts), None)

    if values.get("status") == "invalid_input":
        for p in values.get("errors", []):
            st.error(p)

    elif pending:
        st.subheader("Human review: nothing is sent until you approve")
        st.write(f"**To:** {pending['recipient']}")
        st.write(f"**Subject:** {pending['subject']}")
        if pending["critic_issues"]:
            st.warning("Critic issues still unresolved after the revision limit:\n\n- " + "\n- ".join(pending["critic_issues"]))
        with st.container(border=True):
            st.markdown(pending["body"])

        new_recipient = st.text_input("Recipient", value=pending["recipient"])
        feedback = st.text_area("Requested changes to the content (optional)")
        changed = new_recipient.strip() != pending["recipient"]
        if changed:
            st.info("Recipient changed: use 'Request changes / update' so it can be reviewed and approved again.")

        c1, c2, c3 = st.columns(3)
        if c1.button("Approve and send", type="primary", disabled=changed or bool(feedback.strip())):
            with st.spinner("Sending via Gmail..."):
                graph.invoke(Command(resume={"action": "approve"}), cfg)
            st.rerun()
        if c2.button("Reject"):
            graph.invoke(Command(resume={"action": "reject"}), cfg)
            st.rerun()
        if c3.button("Request changes / update"):
            with st.spinner("Revising..."):
                graph.invoke(Command(resume={"action": "changes", "feedback": feedback,
                                             "recipient": new_recipient}), cfg)
            st.rerun()

    else:
        status = values.get("status", "")
        delivery = values.get("delivery") or {}
        if status == "SENT":
            st.success(delivery.get("detail", "Sent."))
        elif status == "rejected":
            st.info("Rejected. Nothing was sent.")
        elif status in ("FAILED", "UNCERTAIN", "BLOCKED_DUPLICATE", "blocked"):
            st.error(f"{status}: {delivery.get('detail', '')}")
        elif status == "stopped":
            st.warning("Stopped: the human revision limit was reached. Nothing was sent.")
        if values.get("report"):
            with st.expander("Final report", expanded=True):
                st.markdown(values["report"])

with st.expander("Approval and delivery log"):
    st.code(LOG_FILE.read_text(encoding="utf-8") if LOG_FILE.exists() else "No events yet.")