"""
Agent 2: Eligibility Agent.

IMPORTANT:
Uses deterministic Python rules via `check_eligibility_tool` for all eligibility
classifications. Gemini is used strictly to explain the deterministic output in
clear, encouraging student-friendly language, never to make the final decision.
"""

from __future__ import annotations

from typing import Any

from agents.llm_client import invoke_gemini_text
from agents.schemas import AgentState, EligibilityAgentOutput


GROUNDED_ELIGIBILITY_SYSTEM_PROMPT = """You are VidyaSetu AI's Eligibility Explanation Agent for Indian students.
Rules you MUST strictly follow:
1. NEVER change or override the deterministic eligibility status provided to you.
2. NEVER invent scholarship names, deadlines, financial amounts, or extra criteria.
3. If a deadline or benefit says 'Verification required', explicitly state that it requires verification on the official portal.
4. Clearly explain: (a) eligibility status, (b) matched criteria, (c) failed criteria or missing profile info, and (d) official source link.
5. Keep your response concise, accurate, and easy to understand for a student."""


def run_eligibility_agent(
    state: AgentState,
    tools: dict[str, Any],
) -> dict[str, Any]:
    """Execute Agent 2: Deterministic eligibility calculation + grounded explanation."""
    student = state.get("student_profile")
    candidates = state.get("matched_scholarships") or state.get("scholarships", [])
    query = state.get("user_query", "")
    chunks = state.get("retrieved_chunks", [])
    chat_history = state.get("chat_history", [])
    warnings = list(state.get("warnings", []))

    trace = list(state.get("agent_trace", []))
    tool_calls = list(state.get("tool_calls_executed", []))
    trace.append("Eligibility Agent")

    check_tool = tools["check_eligibility_tool"]
    results = [check_tool.invoke({"scholarship_id": sch["id"]}) for sch in candidates]
    tool_calls.append(f"check_eligibility_tool(count={len(candidates)})")

    rank = {
        "Eligible": 0,
        "Possibly Eligible — More Information Required": 1,
        "Not Eligible": 2,
    }
    paired = sorted(zip(candidates, results), key=lambda pair: rank.get(pair[1].get("status", ""), 3))

    assessments = [res for _, res in paired]
    sources = [
        {
            "scholarship_id": sch["id"],
            "title": sch["name"],
            "official_url": sch["official_url"],
            "source_url": sch["source_url"],
            "last_verified_date": sch["last_verified_date"],
        }
        for sch, _ in paired[:5]
    ]

    lines: list[str] = []
    if not student:
        lines.append(
            "You have not saved a **Student Profile** yet, so schemes below are marked "
            "**Possibly Eligible — More Information Required** until your details are provided.\n"
        )

    for sch, res in paired[:5]:
        lines.append(f"### {sch['name']} (`{sch['id']}`)")
        lines.append(f"- **Eligibility Status:** {res['status']}")
        lines.append(f"- **Reason:** {res['explanation']}")
        if res.get("matched_criteria"):
            lines.append(f"- **Matched Criteria:** {'; '.join(res['matched_criteria'])}")
        if res.get("failed_criteria"):
            lines.append(f"- **Unmet Criteria:** {'; '.join(res['failed_criteria'])}")
        if res.get("missing_information"):
            lines.append(f"- **Missing Profile Info:** {', '.join(res['missing_information'])}")
        lines.append(f"- **Deadline:** {sch['application_deadline']}")
        lines.append(f"- **Official Portal:** {sch['official_url']} (Verified: {sch['last_verified_date']})\n")

    deterministic_summary = "\n".join(lines).strip()

    history_snippet = "\n".join(
        f"{m.get('role', 'user').title()}: {m.get('content', '')[:200]}"
        for m in chat_history[-4:]
    )
    rag_context = "\n".join(c.get("text", "")[:380] for c in chunks[:3])
    user_prompt = (
        f"Recent Conversation:\n{history_snippet or 'None'}\n\n"
        f"Student Question: {query}\n\n"
        f"Deterministic Eligibility Assessments (AUTHORITATIVE - DO NOT CHANGE):\n"
        f"{deterministic_summary}\n\n"
        f"Retrieved Official Guideline Snippets:\n{rag_context}"
    )

    gemini_text, err = invoke_gemini_text(GROUNDED_ELIGIBILITY_SYSTEM_PROMPT, user_prompt)
    if err and err not in warnings:
        warnings.append(err)

    used_gemini = bool(gemini_text)
    final_answer = gemini_text if gemini_text else deterministic_summary

    output = EligibilityAgentOutput(assessments=assessments, summary=final_answer)

    return {
        "eligibility_assessments": output.assessments,
        "final_answer": output.summary,
        "active_agent": "Eligibility Agent",
        "sources": sources,
        "used_gemini": used_gemini,
        "warnings": warnings,
        "agent_trace": trace,
        "tool_calls_executed": tool_calls,
        "last_scholarship_id": paired[0][0]["id"] if paired else state.get("last_scholarship_id"),
    }
