"""
Page 5: AI Eligibility Assistant for VidyaSetu AI.

Connects the LangGraph multi-agent workflow (Supervisor -> Search -> Eligibility /
Document / RAG QA) with SQLite, ChromaDB semantic retrieval, conversational
memory (`chat_history` + `last_scholarship_id`), and transparent agent traces.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import streamlit as st

from agents.graph import run_assistant_workflow
from config.settings import DATA_DIR, get_gemini_model
from database.db import get_session
from database.repository import (
    get_student_document_summary,
    get_student_profile,
    list_scholarships,
)
from rag.vector_store import ScholarshipVectorStore, has_configured_gemini_key
from ui.components import render_agent_trace_strip, render_kpi_card, render_section_header


QUICK_QUESTIONS: list[str] = [
    "Which scholarships can I apply for?",
    "Am I eligible for this scholarship?",
    "Why am I not eligible?",
    "Which documents are missing?",
    "What is the application deadline?",
    "How do I apply?",
]


def _get_vector_store(scholarships: list[dict[str, Any]]) -> ScholarshipVectorStore:
    """Initialize or reuse the ChromaDB vector store and ensure it is seeded."""
    if "vector_store" not in st.session_state:
        vs = ScholarshipVectorStore()
        vs.ensure_seeded(scholarships)
        st.session_state["vector_store"] = vs
    return st.session_state["vector_store"]


def _sanitize_filename(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "_", Path(name).name)
    return cleaned or "uploaded_guideline.pdf"


def render_assistant_page() -> None:
    """Render Page 5: AI Eligibility Assistant."""
    render_section_header(
        "AI Eligibility Assistant",
        "LangGraph Multi-Agent Copilot · Deterministic Rules + ChromaDB RAG",
    )

    with get_session() as session:
        scholarships = list_scholarships(session)
        student = get_student_profile(session)
        doc_summaries = {
            s["id"]: get_student_document_summary(session, s["id"])
            for s in scholarships
        }

    vector_store = _get_vector_store(scholarships)

    if "assistant_history" not in st.session_state:
        st.session_state["assistant_history"] = []
    if "assistant_last_sch_id" not in st.session_state:
        st.session_state["assistant_last_sch_id"] = None

    # Top Runtime Telemetry Strip
    key_ready = has_configured_gemini_key()
    t1, t2, t3 = st.columns(3)
    with t1:
        render_kpi_card(
            "LLM Engine",
            get_gemini_model() if key_ready else "Deterministic + RAG",
            "Gemini API active" if key_ready else "Add GEMINI_API_KEY in .env for LLM synthesis",
        )
    with t2:
        render_kpi_card(
            "ChromaDB Chunks",
            str(vector_store.count()),
            f"Embeddings: {vector_store.embedding_mode}",
        )
    with t3:
        render_kpi_card(
            "Student Context",
            student.get("education_level") if student else "No Profile",
            student.get("state") if student else "Create profile for tailored checks",
        )

    if vector_store.last_embedding_error:
        st.caption(f"ℹ️ Embedding fallback notice: {vector_store.last_embedding_error}")

    # Context & Official PDF Upload Controls
    with st.expander("⚙️ Scholarship Context, Memory & Official PDF Upload (PyMuPDF)", expanded=False):
        c_ctx1, c_ctx2 = st.columns([2.4, 1.0])
        with c_ctx1:
            sch_options = ["All Scholarships"] + [s["id"] for s in scholarships]
            id_labels = {s["id"]: f"{s['name']} ({s['id']})" for s in scholarships}
            focus_default = st.session_state.get("assistant_focus_scholarship_id", "All Scholarships")
            if focus_default not in sch_options:
                focus_default = "All Scholarships"

            chosen_focus = st.selectbox(
                "Focus on a Specific Scholarship (Optional)",
                options=sch_options,
                index=sch_options.index(focus_default),
                format_func=lambda x: "All Scholarships (Auto-Search + Follow-up Memory)" if x == "All Scholarships" else id_labels[x],
            )
            st.session_state["assistant_focus_scholarship_id"] = chosen_focus
        with c_ctx2:
            st.write("")
            st.write("")
            if st.button("🧹 Clear Conversation", use_container_width=True):
                st.session_state["assistant_history"] = []
                st.session_state["assistant_last_sch_id"] = None
                st.rerun()

        st.markdown("**Upload Official Scholarship PDF Notification**")
        uploaded_pdf = st.file_uploader(
            "Upload an official government/UGC/AICTE guideline PDF to index into ChromaDB",
            type=["pdf"],
        )
        if uploaded_pdf is not None:
            pdf_dir = DATA_DIR / "pdfs"
            pdf_dir.mkdir(parents=True, exist_ok=True)
            safe_name = _sanitize_filename(uploaded_pdf.name)
            dest = pdf_dir / safe_name
            if st.button("📥 Ingest PDF into ChromaDB", key="ingest_pdf_btn"):
                with st.spinner("Extracting text with PyMuPDF and indexing chunks..."):
                    dest.write_bytes(uploaded_pdf.getbuffer())
                    added = vector_store.ingest_pdf(
                        dest,
                        scholarship_id=chosen_focus if chosen_focus != "All Scholarships" else "OFFICIAL-PDF",
                        title=safe_name,
                        source_url="User-uploaded official PDF",
                    )
                st.success(f"Indexed {added} text chunk(s) from `{safe_name}` into ChromaDB.")

    # Quick Question Prompts
    st.markdown("**Suggested Questions:**")
    q_cols = st.columns(3)
    queued_prompt: str | None = None
    for idx, q_text in enumerate(QUICK_QUESTIONS):
        with q_cols[idx % 3]:
            if st.button(q_text, key=f"quick_q_{idx}", use_container_width=True):
                queued_prompt = q_text

    # Empty State Welcome Card when no messages yet
    if not st.session_state["assistant_history"]:
        with st.container(border=True):
            st.markdown(
                "#### 👋 Ask VidyaSetu AI Anything About Indian Scholarships\n"
                "Your question is routed by a **LangGraph Supervisor** across three specialized agents:\n"
                "- **Scholarship Search Agent:** Filters verified central & state schemes + ChromaDB guidelines.\n"
                "- **Eligibility Agent:** Evaluates your profile using deterministic Python rules (never guessed by AI).\n"
                "- **Document Assistant Agent:** Compares required documents with your saved checklist."
            )

    # Render Chat History
    for msg in st.session_state["assistant_history"]:
        with st.chat_message(msg["role"]):
            if msg["role"] == "assistant":
                mode_lbl = "Gemini + Deterministic" if msg.get("used_gemini") else "Deterministic + Local RAG"
                render_agent_trace_strip(msg.get("agent_trace", []), mode_lbl)
            st.markdown(msg["content"])
            if msg.get("tool_calls"):
                st.caption(f"🛠️ Tools executed: `{'`, `'.join(msg['tool_calls'])}`")
            if msg.get("rag_citations"):
                with st.expander("🔎 Retrieved Knowledge Base Evidence (ChromaDB)", expanded=False):
                    for cit in msg["rag_citations"]:
                        st.markdown(
                            f"- **{cit['title']}** (Page {cit['page']}, Similarity `{cit['score']:.2f}`): "
                            f"{cit['excerpt']}..."
                        )
            if msg.get("sources"):
                with st.expander("📚 Verified Sources & Official Links", expanded=False):
                    for src in msg["sources"]:
                        st.markdown(
                            f"- **{src['title']}** (`{src['scholarship_id']}`) — "
                            f"[Official Portal]({src['official_url']}) | "
                            f"[Source]({src['source_url']}) *(Verified: {src['last_verified_date']})*"
                        )

    user_input = st.chat_input("Ask about scholarships, eligibility, missing documents, or deadlines...")
    prompt = queued_prompt or user_input

    if prompt:
        prior_history = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state["assistant_history"]
        ]
        st.session_state["assistant_history"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        focus_id = st.session_state.get("assistant_focus_scholarship_id")
        selected_sch_id = None if (not focus_id or focus_id == "All Scholarships") else focus_id

        with st.chat_message("assistant"):
            with st.spinner("Supervisor is routing your request through LangGraph agents..."):
                response = run_assistant_workflow(
                    user_query=prompt,
                    scholarships=scholarships,
                    student_profile=student,
                    selected_scholarship_id=selected_sch_id,
                    last_scholarship_id=st.session_state.get("assistant_last_sch_id"),
                    chat_history=prior_history,
                    document_summaries=doc_summaries,
                    vector_store=vector_store,
                )

            mode_lbl = "Gemini + Deterministic" if response.used_gemini else "Deterministic + Local RAG"
            render_agent_trace_strip(response.agent_trace, mode_lbl)
            st.markdown(response.answer)

            if response.warnings and not response.used_gemini:
                st.caption(f"ℹ️ {response.warnings[0]}")

            if response.tool_calls_executed:
                st.caption(f"🛠️ Tools executed: `{'`, `'.join(response.tool_calls_executed)}`")

            if response.rag_citations:
                with st.expander("🔎 Retrieved Knowledge Base Evidence (ChromaDB)", expanded=False):
                    for cit in response.rag_citations:
                        st.markdown(
                            f"- **{cit.title}** (Page {cit.page}, Similarity `{cit.score:.2f}`): "
                            f"{cit.excerpt}..."
                        )

            if response.sources:
                with st.expander("📚 Verified Sources & Official Links", expanded=True):
                    for src in response.sources:
                        st.markdown(
                            f"- **{src.title}** (`{src.scholarship_id}`) — "
                            f"[Official Portal]({src.official_url}) | "
                            f"[Source]({src.source_url}) *(Verified: {src.last_verified_date})*"
                        )

        if response.last_scholarship_id:
            st.session_state["assistant_last_sch_id"] = response.last_scholarship_id

        st.session_state["assistant_history"].append(
            {
                "role": "assistant",
                "content": response.answer,
                "active_agent": response.active_agent,
                "intent": response.intent,
                "agent_trace": response.agent_trace,
                "tool_calls": response.tool_calls_executed,
                "used_gemini": response.used_gemini,
                "rag_citations": [c.model_dump() for c in response.rag_citations],
                "sources": [s.model_dump() for s in response.sources],
            }
        )
        if queued_prompt:
            st.rerun()
