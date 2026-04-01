"""Streamlit chat app — RAG over documents (HTML, PDF, DOCX, TXT, MD) with structured metadata filters."""

import sys
from pathlib import Path

# Allow imports
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import streamlit as st
from agent import RAGAgent


st.set_page_config(page_title="RAG Document Search", page_icon="🔍", layout="wide")
st.title("🔍 RAG Document Search")
st.caption("Ask questions over indexed documents (HTML, PDF, DOCX, TXT, MD) with automatic metadata filtering")

# ── Sidebar: facet info ──
with st.sidebar:
    st.header("ℹ️ Available Filters")
    st.markdown("""
    The agent **automatically extracts** filters from your query.

    **Area**: Safety, Environment, Health
    **Type**: Regulation, Guideline, Training, Manual, Policy, Standard, Report, Procedure, Checklist
    **Jurisdiction**: Federal, California, Texas, Oregon
    **Date range**: e.g. "from 2023", "before 2024"

    *Example queries:*
    - "Compare hazmat storage regulations from 2023 to 2025"
    - "What California compliance requirements changed between 2021 and 2024?"
    - "What water quality guidelines exist across Oregon and California?"
    - "What ergonomic and noise exposure standards protect workers?"
    - "Summarize all federal safety procedures and inspection checklists"
    - "What safety documents were published after 2024 at the federal level?"
    """)

# ── Session state ──
if "messages" not in st.session_state:
    st.session_state.messages = []
if "agent" not in st.session_state:
    st.session_state.agent = RAGAgent()
    st.session_state.agent.initialize()

# ── Display chat history ──
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

        # Show filters and citations for assistant messages
        if msg["role"] == "assistant" and msg.get("filters"):
            with st.expander("🔎 Filters Applied"):
                st.json(msg["filters"])

        if msg["role"] == "assistant" and msg.get("citations"):
            with st.expander(f"📚 References ({len(msg['citations'])} sources)"):
                for i, cite in enumerate(msg["citations"], 1):
                    st.markdown(f"""
**[{i}] {cite.get('title', 'Unknown')}**
- **Area**: {cite.get('Area', 'N/A')} | **Type**: {cite.get('Type', 'N/A')} | **Jurisdiction**: {cite.get('Jurisdiction', 'N/A')}
- **Date Modified**: {cite.get('DateModified', 'N/A')} | **Chunk**: {cite.get('chunk_index', 'N/A')}
- **Source**: `{cite.get('source_url', 'N/A')}`

> {cite.get('content', '')[:500]}{'...' if len(cite.get('content', '')) > 500 else ''}

---
""")

# ── Chat input ──
if prompt := st.chat_input("Ask a question about the documents..."):
    # Display user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get agent response
    with st.chat_message("assistant"):
        with st.spinner("Searching documents and generating answer..."):
            try:
                result = st.session_state.agent.ask(prompt)

                answer = result["answer"]
                filters = result["filters_applied"]
                citations = result["citations"]

                st.markdown(answer)

                if filters:
                    with st.expander("🔎 Filters Applied"):
                        st.json(filters)

                if citations:
                    with st.expander(f"📚 References ({len(citations)} sources)"):
                        for i, cite in enumerate(citations, 1):
                            st.markdown(f"""
**[{i}] {cite.get('title', 'Unknown')}**
- **Area**: {cite.get('Area', 'N/A')} | **Type**: {cite.get('Type', 'N/A')} | **Jurisdiction**: {cite.get('Jurisdiction', 'N/A')}
- **Date Modified**: {cite.get('DateModified', 'N/A')} | **Chunk**: {cite.get('chunk_index', 'N/A')}
- **Source**: `{cite.get('source_url', 'N/A')}`

> {cite.get('content', '')[:500]}{'...' if len(cite.get('content', '')) > 500 else ''}

---
""")

                # Store in session
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "filters": filters,
                    "citations": citations,
                })

            except Exception as e:
                error_msg = f"❌ Error: {e}"
                st.error(error_msg)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_msg,
                })
