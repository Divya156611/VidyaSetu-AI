"""
Agent 3: Document Assistant Agent.

Uses `get_document_checklist_tool` to identify required documents, compare them
against the student's saved SQLite checklist, and explain each document's purpose.
"""

from __future__ import annotations

from typing import Any

from agents.llm_client import invoke_gemini_text
from agents.schemas import AgentState, DocumentAgentOutput, DocumentChecklistItem


GROUNDED_DOCUMENT_SYSTEM_PROMPT = """You are VidyaSetu AI's Document Assistant Agent for Indian scholarship applicants.
Rules:
1. Only list documents explicitly present in the provided scholarship requirements.
2. Highlight which documents are already marked 'Ready' vs 'Missing / Pending' or 'Not Yet Tracked'.
3. Briefly explain the purpose of each required document.
4. NEVER ask the student to share Aadhaar numbers, bank account numbers, or passwords."""


def run_document_agent(
    state: AgentState,
    tools: dict[str, Any],
) -> dict[str, Any]:
    """Execute Agent 3: Personalized document checklist & purpose explanation."""
    candidates = state.get("matched_scholarships") or state.get("scholarships", [])
    query = state.get("user_query", "")
    warnings = list(state.get("warnings", []))

    trace = list(state.get("agent_trace", []))
    tool_calls = list(state.get("tool_calls_executed", []))
    trace.append("Document Assistant Agent")

    if not candidates:
        return {
            "document_checklist": [],
            "final_answer": "Please select or search for a scholarship first so I can prepare your document checklist.",
            "active_agent": "Document Assistant Agent",
            "sources": [],
            "used_gemini": False,
            "agent_trace": trace,
            "tool_calls_executed": tool_calls,
        }

    target = candidates[0]
    sch_id = target["id"]
    doc_tool = tools["get_document_checklist_tool"]
    tool_output = doc_tool.invoke({"scholarship_id": sch_id})
    tool_calls.append(f"get_document_checklist_tool(scholarship_id={sch_id})")

    checklist_items = [DocumentChecklistItem(**item) for item in tool_output.get("items", [])]

    lines = [
        f"### Personalized Document Checklist — {target['name']} (`{sch_id}`)",
        "",
    ]
    for item in checklist_items:
        badge = "✅" if item.status == "Ready" else ("⏳" if item.status == "Missing / Pending" else "📋")
        lines.append(f"- {badge} **{item.document_name}** (*{item.status}*): {item.purpose}")

    lines.append(
        "\n> 🔒 **Privacy reminder:** Keep your documents ready for upload on the official portal "
        f"({target['official_url']}). Never share Aadhaar numbers or bank credentials in chat."
    )
    deterministic_summary = "\n".join(lines)

    gemini_text, err = invoke_gemini_text(
        GROUNDED_DOCUMENT_SYSTEM_PROMPT,
        f"Student Question: {query}\n\nChecklist Data:\n{deterministic_summary}",
    )
    if err and err not in warnings:
        warnings.append(err)

    used_gemini = bool(gemini_text)
    final_answer = gemini_text if gemini_text else deterministic_summary

    output = DocumentAgentOutput(
        scholarship_id=sch_id,
        scholarship_name=target["name"],
        checklist=checklist_items,
        summary=final_answer,
    )

    return {
        "document_checklist": [c.model_dump() for c in output.checklist],
        "final_answer": output.summary,
        "active_agent": "Document Assistant Agent",
        "sources": [
            {
                "scholarship_id": sch_id,
                "title": target["name"],
                "official_url": target["official_url"],
                "source_url": target["source_url"],
                "last_verified_date": target["last_verified_date"],
            }
        ],
        "used_gemini": used_gemini,
        "warnings": warnings,
        "agent_trace": trace,
        "tool_calls_executed": tool_calls,
        "last_scholarship_id": sch_id,
    }
