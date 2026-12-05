import pandas as pd
import streamlit as st

import audit
import rag
from config import CHAT_MODEL

st.set_page_config(page_title="Offline SOP Assistant", layout="wide")
audit.init()

st.title("Offline SOP Assistant")
st.caption("Answers only from approved, effective SOP versions. Runs fully on this machine. Every query is audit-logged.")

with st.sidebar:
    user = st.text_input("User ID (required for audit trail)")
    model = st.selectbox("Model", [CHAT_MODEL, "qwen2.5:7b"])
    if st.button("Rebuild index"):
        import ingest
        n = ingest.build()
        rag.reload_index()
        st.success(f"Indexed {n} chunks")
    st.markdown("**Documents in index**")
    try:
        for d, v, s, t in rag.list_documents():
            st.write(f"{'✅' if s == 'Effective' else '⛔'} {d} v{v} ({s})")
    except Exception:
        st.warning("Index not built. Run ingest.py or click Rebuild index.")

tab_ask, tab_audit = st.tabs(["Ask", "Audit log"])

with tab_ask:
    with st.form("ask"):
        q = st.text_input("Your question", placeholder="Within how many hours must a deviation be reported?")
        go = st.form_submit_button("Ask")
    if go:
        if not user.strip():
            st.error("Enter a User ID in the sidebar first.")
        elif not q.strip():
            st.error("Enter a question.")
        else:
            with st.spinner("Searching approved SOPs..."):
                res = rag.answer(q, model)
            srcs = [f"{s['doc_id']} v{s['version']} Section {s['section']}" for s in res["sources"]]
            audit.log(user.strip(), q, res["answer"], srcs, model, res["refused"])
            if res["refused"]:
                st.warning(res["answer"])
            else:
                st.success(res["answer"])
                st.markdown("**Sources**")
                for s in res["sources"]:
                    with st.expander(f"[{s['tag']}] {s['doc_id']} v{s['version']}, Section {s['section']}  (similarity {s['score']})"):
                        st.write(s["text"])
            st.caption("AI-generated draft. Verify against the controlled document before acting. Logged to audit trail.")

with tab_audit:
    if st.button("Verify audit log integrity"):
        ok, bad = audit.verify()
        st.success("Audit chain intact.") if ok else st.error(f"Tampering detected at record {bad}.")
    rows = audit.read_all()
    st.dataframe(pd.DataFrame(rows), use_container_width=True)
