"""
Agent 1: Scholarship Search Agent.

Understands student requirements, invokes LangChain tools for Pandas filtering
and ChromaDB semantic retrieval, and resolves conversational follow-up context.
"""

from __future__ import annotations

import re
from typing import Any

from agents.schemas import AgentState, SearchAgentOutput
from data.scholarships_seed import INDIAN_STATES_AND_UTS


def _extract_filters_from_query(
    query: str,
    student_profile: dict[str, Any] | None,
    supervisor_keywords: str = "",
) -> dict[str, Any]:
    """Extract safe filter hints from the student's question and profile."""
    combined = f"{query} {supervisor_keywords}".strip()
    q_lower = combined.lower()
    filters: dict[str, Any] = {
        "state": "All",
        "education_level": "All",
        "category": "All",
        "keyword": "",
    }

    for state_name in INDIAN_STATES_AND_UTS:
        if state_name.lower() in q_lower:
            filters["state"] = state_name
            break

    if (
        filters["state"] == "All"
        and student_profile
        and any(tok in q_lower for tok in [" i ", "my ", "for me", "am i", "can i"])
    ):
        dom = student_profile.get("domicile_state") or student_profile.get("state")
        if dom:
            filters["state"] = dom

    if any(w in q_lower for w in ["postgraduate", "pg", "masters", "m.tech", "msc", "ma ", "mba"]):
        filters["education_level"] = "Postgraduate (PG)"
    elif any(w in q_lower for w in ["undergraduate", "ug", "b.tech", "btech", "b.e", "degree", "college"]):
        filters["education_level"] = "Undergraduate (UG)"
    elif any(w in q_lower for w in ["diploma", "iti", "polytechnic"]):
        filters["education_level"] = "Technical Diploma / ITI"
    elif any(w in q_lower for w in ["class 9", "class 10", "school", "class 11", "class 12"]):
        filters["education_level"] = (
            "School (Class 11-12)" if ("11" in q_lower or "12" in q_lower) else "School (Class 9-10)"
        )
    elif student_profile and student_profile.get("education_level") and any(
        tok in q_lower for tok in [" i ", "my ", "for me", "am i", "can i"]
    ):
        filters["education_level"] = student_profile["education_level"]

    for cat in ["SC", "ST", "OBC", "EWS"]:
        if re.search(rf"\b{cat.lower()}\b", q_lower):
            filters["category"] = cat
            break

    for kw in [
        "pragati",
        "saksham",
        "ishan",
        "single girl",
        "minority",
        "nmmss",
        "svmcm",
        "mahadbt",
        "central sector",
        "pm-usp",
        "aicte",
        "ugc",
    ]:
        if kw in q_lower:
            filters["keyword"] = kw
            break

    return filters


def _is_followup_reference(query: str) -> bool:
    q = query.lower()
    return any(
        phrase in q
        for phrase in [
            "this scholarship",
            "that scholarship",
            "this scheme",
            "that scheme",
            "for it",
            "about it",
            "what about its",
            "deadline for this",
        ]
    )


def run_search_agent(
    state: AgentState,
    tools: dict[str, Any],
) -> dict[str, Any]:
    """Execute Agent 1: Scholarship Search Agent using LangChain tools."""
    query = state.get("user_query", "")
    scholarships = state.get("scholarships", [])
    student = state.get("student_profile")
    selected_id = state.get("selected_scholarship_id") or state.get("target_scholarship_id")
    last_id = state.get("last_scholarship_id")

    trace = list(state.get("agent_trace", []))
    tool_calls = list(state.get("tool_calls_executed", []))
    trace.append("Scholarship Search Agent")

    search_tool = tools["search_scholarships_tool"]
    rag_tool = tools["retrieve_rag_guidelines_tool"]

    # Resolve explicit selection or conversational follow-up reference
    focus_id = selected_id or (last_id if _is_followup_reference(query) else None)
    if focus_id:
        selected = [s for s in scholarships if s["id"] == focus_id]
        if selected:
            chunks = rag_tool.invoke({"query": query, "scholarship_id": focus_id, "top_k": 3})
            tool_calls.append(f"retrieve_rag_guidelines_tool(scholarship_id={focus_id})")
            return {
                "matched_scholarships": selected,
                "retrieved_chunks": chunks,
                "last_scholarship_id": selected[0]["id"],
                "active_agent": "Scholarship Search Agent",
                "agent_trace": trace,
                "tool_calls_executed": tool_calls,
            }

    filters = _extract_filters_from_query(
        query, student, supervisor_keywords=state.get("search_keywords", "")
    )
    matched = search_tool.invoke(
        {
            "keyword": filters["keyword"],
            "state": filters["state"],
            "education_level": filters["education_level"],
            "category": filters["category"],
        }
    )
    tool_calls.append(
        f"search_scholarships_tool(state={filters['state']}, level={filters['education_level']})"
    )

    retrieved_chunks = rag_tool.invoke({"query": query, "scholarship_id": None, "top_k": 4})
    tool_calls.append("retrieve_rag_guidelines_tool(top_k=4)")

    if not matched and retrieved_chunks:
        rag_ids = {c.get("scholarship_id") for c in retrieved_chunks if c.get("scholarship_id")}
        matched = [s for s in scholarships if s["id"] in rag_ids]

    if not matched:
        matched = scholarships[:5]

    output = SearchAgentOutput(
        matched_scholarship_ids=[s["id"] for s in matched],
        summary=f"Found {len(matched)} relevant verified scholarship record(s).",
        applied_filters={k: str(v) for k, v in filters.items() if v and v != "All"},
    )

    return {
        "matched_scholarships": matched,
        "retrieved_chunks": retrieved_chunks,
        "last_scholarship_id": matched[0]["id"] if len(matched) == 1 else state.get("last_scholarship_id"),
        "active_agent": "Scholarship Search Agent",
        "route_reasoning": output.summary,
        "agent_trace": trace,
        "tool_calls_executed": tool_calls,
    }
