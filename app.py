"""Ask your documents (Streamlit chat).

Run:  streamlit run app.py
"""

from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as st

from docchat.answer import ask, has_credentials
from docchat.loader import SUPPORTED, load, load_folder
from docchat.search import Index

SAMPLES = Path(__file__).parent / "sample_data" / "docs"

st.set_page_config(page_title="Ask your documents", page_icon="💬", layout="centered")
st.title("💬 Ask your documents")
st.caption("Answers come only from your documents, and every answer shows the passage it came from. "
           "If the answer isn't there, it says so.")

with st.sidebar:
    st.header("Documents")
    uploads = st.file_uploader("Add your own (PDF, Markdown, text)", type=[s.lstrip(".") for s in SUPPORTED],
                               accept_multiple_files=True)
    modes = ["Claude (AI)", "Offline (no AI)"] if has_credentials() else ["Offline (no AI)"]
    mode = st.radio("Answer with", modes)
    if not has_credentials():
        st.info("Offline mode quotes the best-matching sentences. Add an Anthropic credential for "
                "written answers with sentence-level citations.")
    st.caption("Sample: a made-up gym's membership, class and facilities policies.")


@st.cache_resource(show_spinner=False)
def sample_index() -> Index:
    return Index(load_folder(SAMPLES))


if uploads:
    key = tuple((u.name, u.size) for u in uploads)
    if st.session_state.get("upload_key") != key:
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for u in uploads:
                p = Path(tmp) / Path(u.name).name
                p.write_bytes(u.getvalue())
                paths.append(p)
            st.session_state["index"] = Index(load(paths))
        st.session_state["upload_key"] = key
        st.session_state["chat"] = []
    index = st.session_state["index"]
else:
    index = sample_index()

st.session_state.setdefault("chat", [])
for turn in st.session_state["chat"]:
    with st.chat_message(turn["role"]):
        st.markdown(turn["text"])
        for s in turn.get("sources", []):
            st.caption(f"📄 {s[0]}: “{s[1]}”")

if not st.session_state["chat"]:
    st.write("Try: *Can I freeze my membership?* · *What time is yoga?* · *Do you have a pool?*")

if question := st.chat_input("Ask a question"):
    st.session_state["chat"].append({"role": "user", "text": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Looking it up"):
            ans = ask(index, question, mode="claude" if mode.startswith("Claude") else "offline")
        st.markdown(ans.text)
        sources = [(s.passage.label, s.quote) for s in ans.sources]
        for label, quote in sources:
            st.caption(f"📄 {label}: “{quote}”")
    st.session_state["chat"].append({"role": "assistant", "text": ans.text, "sources": sources})
