"""
LangChain @tool definitions for VidyaSetu AI Agents.

Each tool wraps verified deterministic logic (Pandas filtering, deterministic
Python eligibility checking, SQLite document summaries, and ChromaDB retrieval)
so agents never fabricate scholarship facts or execute unsafe dynamic SQL.
"""

from __future__ import annotations

from typing import Any, Optional

from langchain_core.tools import tool

from database.repository import DOCUMENT_PURPOSES
from engine.eligibility import evaluate_eligibility
from engine.search import filter_scholarships
from rag.vector_store import ScholarshipVectorStore


def build_scholarship_tools(
    *,
    scholarships: list[dict[str, Any]],
    student_profile: Optional[dict[str, Any]],
    document_summaries: dict[str, list[dict[str, Any]]],
    vector_store: Optional[ScholarshipVectorStore] = None,
) -> dict[str, Any]:
    """
    Build a bound set of LangChain tools scoped to the current session's
    verified dataset, student profile, and ChromaDB vector store.
    """

    @tool
    def search_scholarships_tool(
        keyword: str = "",
        state: str = "All",
        education_level: str = "All",
        category: str = "All",
    ) -> list[dict[str, Any]]:
        """Search verified Indian scholarships using Pandas structured filters."""
        return filter_scholarships(
            scholarships,
            query=keyword,
            state=state,
            education_level=education_level,
            category=category,
        )

    @tool
    def check_eligibility_tool(scholarship_id: str) -> dict[str, Any]:
        """Run deterministic Python eligibility check for a specific scholarship ID."""
        target = next((s for s in scholarships if s["id"] == scholarship_id), None)
        if target is None:
            return {"error": f"Scholarship '{scholarship_id}' not found."}
        return evaluate_eligibility(student_profile, target).model_dump()

    @tool
    def retrieve_rag_guidelines_tool(
        query: str,
        scholarship_id: Optional[str] = None,
        top_k: int = 4,
    ) -> list[dict[str, Any]]:
        """Retrieve semantically relevant official scholarship passages from ChromaDB."""
        if vector_store is None:
            return []
        return [
            chunk.model_dump()
            for chunk in vector_store.retrieve(query, k=top_k, scholarship_id=scholarship_id)
        ]

    @tool
    def get_document_checklist_tool(scholarship_id: str) -> dict[str, Any]:
        """Compare required scholarship documents against the student's tracked checklist."""
        target = next((s for s in scholarships if s["id"] == scholarship_id), None)
        if target is None:
            return {"error": f"Scholarship '{scholarship_id}' not found.", "items": []}

        saved_docs = {d["document_name"]: d for d in document_summaries.get(scholarship_id, [])}
        items = []
        for doc_name in target.get("required_documents", []):
            saved = saved_docs.get(doc_name)
            if saved is None:
                status = "Not Yet Tracked"
                purpose = DOCUMENT_PURPOSES.get(
                    doc_name,
                    "Required by the scholarship provider to verify eligibility on the official portal.",
                )
            else:
                status = "Ready" if saved["is_ready"] else "Missing / Pending"
                purpose = saved.get("purpose") or DOCUMENT_PURPOSES.get(doc_name, "")
            items.append(
                {
                    "document_name": doc_name,
                    "purpose": purpose,
                    "status": status,
                }
            )
        return {
            "scholarship_id": target["id"],
            "scholarship_name": target["name"],
            "items": items,
        }

    return {
        "search_scholarships_tool": search_scholarships_tool,
        "check_eligibility_tool": check_eligibility_tool,
        "retrieve_rag_guidelines_tool": retrieve_rag_guidelines_tool,
        "get_document_checklist_tool": get_document_checklist_tool,
    }
