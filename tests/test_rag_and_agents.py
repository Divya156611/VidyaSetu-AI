"""
Unit & integration tests for PyMuPDF + ChromaDB RAG pipeline, LangChain tools,
and LangGraph multi-agent workflow (Supervisor, Search, Eligibility, Documents, Memory).
"""

from __future__ import annotations

import pymupdf

from agents.graph import run_assistant_workflow
from agents.tools import build_scholarship_tools
from data.scholarships_seed import VERIFIED_SCHOLARSHIPS
from rag.vector_store import ScholarshipVectorStore


def test_rag_catalog_seeding_and_pdf_ingestion(tmp_path) -> None:
    """Verify ChromaDB seeds the catalog and PyMuPDF ingests an official PDF cleanly."""
    chroma_dir = tmp_path / "chroma_test"
    vs = ScholarshipVectorStore(persist_dir=chroma_dir, use_gemini_embeddings=False)
    count = vs.ensure_seeded(VERIFIED_SCHOLARSHIPS)
    assert count >= len(VERIFIED_SCHOLARSHIPS)

    sample_pdf = tmp_path / "sample_guideline.pdf"
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text(
        (72, 72),
        "AICTE Pragati Scholarship Official Notification: Girl students in technical degree courses.",
    )
    doc.save(str(sample_pdf))
    doc.close()

    added = vs.ingest_pdf(
        sample_pdf,
        scholarship_id="AICTE-PRAGATI-002",
        title="Pragati Test PDF",
        source_url="https://www.aicte-india.org/",
    )
    assert added >= 1

    hits = vs.retrieve("AICTE Pragati girl students technical degree", k=3)
    assert len(hits) >= 1
    assert any(h.scholarship_id == "AICTE-PRAGATI-002" for h in hits)


def test_langchain_tools_execute_deterministically(tmp_path) -> None:
    """Verify LangChain @tool wrappers return deterministic structured results."""
    vs = ScholarshipVectorStore(persist_dir=tmp_path / "chroma_tools", use_gemini_embeddings=False)
    vs.ensure_seeded(VERIFIED_SCHOLARSHIPS)

    student = {
        "state": "West Bengal",
        "domicile_state": "West Bengal",
        "gender": "Female",
        "education_level": "Undergraduate (UG)",
        "course_or_degree": "B.Tech Computer Science",
        "academic_percentage": 84.0,
        "annual_family_income_inr": 200_000,
    }
    tools = build_scholarship_tools(
        scholarships=VERIFIED_SCHOLARSHIPS,
        student_profile=student,
        document_summaries={},
        vector_store=vs,
    )

    found = tools["search_scholarships_tool"].invoke({"state": "West Bengal", "education_level": "Undergraduate (UG)"})
    assert any(s["id"] == "WB-SVMCM-010" for s in found)

    elig = tools["check_eligibility_tool"].invoke({"scholarship_id": "AICTE-PRAGATI-002"})
    assert elig["status"] == "Eligible"

    checklist = tools["get_document_checklist_tool"].invoke({"scholarship_id": "AICTE-PRAGATI-002"})
    assert checklist["scholarship_id"] == "AICTE-PRAGATI-002"
    assert len(checklist["items"]) >= 3


def test_langgraph_supervisor_routes_and_keeps_memory(tmp_path, monkeypatch) -> None:
    """Verify Supervisor routes all 3 agents, tracks tools/traces, and preserves follow-up memory."""
    monkeypatch.setenv("GEMINI_API_KEY", "")
    vs = ScholarshipVectorStore(persist_dir=tmp_path / "chroma_agents", use_gemini_embeddings=False)
    vs.ensure_seeded(VERIFIED_SCHOLARSHIPS)

    student = {
        "state": "West Bengal",
        "domicile_state": "West Bengal",
        "gender": "Female",
        "education_level": "Undergraduate (UG)",
        "course_or_degree": "B.Tech Computer Science",
        "academic_percentage": 84.0,
        "annual_family_income_inr": 200_000,
    }

    # 1. Search intent
    resp_search = run_assistant_workflow(
        user_query="Find scholarships for West Bengal undergraduate students",
        scholarships=VERIFIED_SCHOLARSHIPS,
        student_profile=student,
        vector_store=vs,
    )
    assert resp_search.intent == "search"
    assert "Supervisor" in resp_search.agent_trace
    assert len(resp_search.tool_calls_executed) >= 1
    assert len(resp_search.sources) >= 1
    assert len(resp_search.rag_citations) >= 1

    # 2. Eligibility intent
    resp_elig = run_assistant_workflow(
        user_query="Am I eligible for AICTE Pragati scholarship?",
        scholarships=VERIFIED_SCHOLARSHIPS,
        student_profile=student,
        selected_scholarship_id="AICTE-PRAGATI-002",
        vector_store=vs,
    )
    assert resp_elig.intent == "eligibility"
    assert resp_elig.active_agent == "Eligibility Agent"
    assert resp_elig.agent_trace == ["Supervisor", "Scholarship Search Agent", "Eligibility Agent"]
    assert resp_elig.eligibility_assessments[0]["status"] == "Eligible"
    assert resp_elig.last_scholarship_id == "AICTE-PRAGATI-002"

    # 3. Follow-up Document intent using memory (no selected_scholarship_id passed!)
    resp_docs = run_assistant_workflow(
        user_query="Which documents are missing for this scholarship?",
        scholarships=VERIFIED_SCHOLARSHIPS,
        student_profile=student,
        last_scholarship_id=resp_elig.last_scholarship_id,
        chat_history=[
            {"role": "user", "content": "Am I eligible for AICTE Pragati scholarship?"},
            {"role": "assistant", "content": resp_elig.answer},
        ],
        vector_store=vs,
    )
    assert resp_docs.intent == "documents"
    assert resp_docs.active_agent == "Document Assistant Agent"
    assert resp_docs.last_scholarship_id == "AICTE-PRAGATI-002"
    assert len(resp_docs.document_checklist) >= 3
