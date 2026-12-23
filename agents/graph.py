"""
Supervisor & LangGraph Multi-Agent Workflow for VidyaSetu AI.

Workflow Topology:
    START -> supervisor -> search_agent
                               |
         +---------------------+---------------------+
         | (intent == eligibility)                   | (intent == documents)
         v                                           v
  eligibility_agent                           document_agent
         |                                           |
         +---------------------+---------------------+
                               | (intent == search or general_qa)
                               v
                          rag_qa_node -> END

Features:
- Pydantic structured Supervisor routing via Gemini (with deterministic fallback)
- Genuine LangChain @tool execution tracked in `tool_calls_executed`
- Conversational memory (`chat_history` + `last_scholarship_id`)
- Retrieved RAG snippet citations (`rag_citations`) with page & similarity scores
"""

from __future__ import annotations

from typing import Any, Optional

from langgraph.graph import END, START, StateGraph

from agents.document_agent import run_document_agent
from agents.eligibility_agent import run_eligibility_agent
from agents.llm_client import invoke_gemini_structured, invoke_gemini_text
from agents.schemas import (
    AgentState,
    AssistantResponse,
    DocumentChecklistItem,
    RAGCitation,
    RouteIntent,
    SourceReference,
    SupervisorRoute,
)
from agents.search_agent import run_search_agent
from agents.tools import build_scholarship_tools
from rag.vector_store import ScholarshipVectorStore


SUPERVISOR_SYSTEM_PROMPT = """You are the Supervisor Router for VidyaSetu AI.
Classify the student's message into one intent:
- 'search': discovering, finding, listing, or comparing scholarships
- 'eligibility': checking if the student qualifies, why they are or aren't eligible, or missing criteria
- 'documents': required certificates, mark sheets, affidavits, or document checklist status
- 'general_qa': deadlines, application steps, benefits, or general questions about a scheme

If the student refers to a scholarship by name or follow-up pronoun ('it', 'this scheme'), return its exact scholarship ID from the provided catalog if clear, otherwise null."""

GENERAL_QA_SYSTEM_PROMPT = """You are VidyaSetu AI, an honest and helpful scholarship assistant for Indian students.
Rules:
1. Answer ONLY using the verified scholarship records and retrieved context provided below.
2. NEVER invent deadlines, scholarship schemes, or benefit amounts.
3. When deadlines or benefits say 'Verification required', clearly tell the student to verify them on the official portal.
4. Always cite the official portal URL and last verified date."""


def _classify_intent_deterministic(query: str) -> RouteIntent:
    """Deterministic intent classifier used when Gemini is unconfigured or offline."""
    q = query.lower()
    if any(
        w in q
        for w in [
            "document",
            "certificate",
            "missing doc",
            "checklist",
            "mark sheet",
            "affidavit",
            "upload",
        ]
    ):
        return "documents"
    if any(
        w in q
        for w in [
            "eligible",
            "eligibility",
            "qualify",
            "why am i not",
            "can i apply",
            "am i",
        ]
    ):
        return "eligibility"
    if any(
        w in q
        for w in [
            "find",
            "search",
            "list",
            "show",
            "recommend",
            "scholarships for",
            "which scholarships",
        ]
    ):
        return "search"
    return "general_qa"


def build_vidyasetu_graph(
    *,
    scholarships: list[dict[str, Any]],
    student_profile: Optional[dict[str, Any]] = None,
    document_summaries: Optional[dict[str, list[dict[str, Any]]]] = None,
    vector_store: Optional[ScholarshipVectorStore] = None,
):
    """Build and compile the LangGraph StateGraph orchestrator with bound tools."""
    tools = build_scholarship_tools(
        scholarships=scholarships,
        student_profile=student_profile,
        document_summaries=document_summaries or {},
        vector_store=vector_store,
    )
    catalog_index = "\n".join(f"- {s['id']}: {s['name']}" for s in scholarships[:20])

    def supervisor_node(state: AgentState) -> dict[str, Any]:
        query = state.get("user_query", "").strip()
        warnings = list(state.get("warnings", []))
        trace = ["Supervisor"]

        if not query:
            return {
                "intent": "general_qa",
                "error": "Please enter a question about scholarships, eligibility, or documents.",
                "active_agent": "Supervisor",
                "agent_trace": trace,
            }

        history_text = "\n".join(
            f"{m.get('role', 'user')}: {m.get('content', '')[:160]}"
            for m in state.get("chat_history", [])[-4:]
        )
        sup_prompt = (
            f"Catalog IDs:\n{catalog_index}\n\n"
            f"Last Discussed Scholarship ID: {state.get('last_scholarship_id') or 'None'}\n"
            f"Selected Scholarship ID: {state.get('selected_scholarship_id') or 'None'}\n"
            f"Recent Conversation:\n{history_text or 'None'}\n\n"
            f"Current Student Query: {query}"
        )

        route, err = invoke_gemini_structured(SupervisorRoute, SUPERVISOR_SYSTEM_PROMPT, sup_prompt)
        if route is not None:
            valid_ids = {s["id"] for s in scholarships}
            target_id = route.target_scholarship_id if route.target_scholarship_id in valid_ids else None
            return {
                "intent": route.intent,
                "target_scholarship_id": target_id,
                "search_keywords": route.search_keywords,
                "route_reasoning": route.reasoning or f"Gemini Supervisor routed to '{route.intent}'.",
                "active_agent": "Supervisor",
                "agent_trace": trace,
                "warnings": warnings,
            }

        if err and err not in warnings:
            warnings.append(err)

        intent = _classify_intent_deterministic(query)
        return {
            "intent": intent,
            "target_scholarship_id": None,
            "search_keywords": "",
            "route_reasoning": f"Supervisor routed query to '{intent}' workflow.",
            "active_agent": "Supervisor",
            "agent_trace": trace,
            "warnings": warnings,
        }

    def search_node(state: AgentState) -> dict[str, Any]:
        return run_search_agent(state, tools=tools)

    def eligibility_node(state: AgentState) -> dict[str, Any]:
        return run_eligibility_agent(state, tools=tools)

    def document_node(state: AgentState) -> dict[str, Any]:
        return run_document_agent(state, tools=tools)

    def rag_qa_node(state: AgentState) -> dict[str, Any]:
        matched = state.get("matched_scholarships", [])
        chunks = state.get("retrieved_chunks", [])
        query = state.get("user_query", "")
        intent = state.get("intent", "general_qa")
        warnings = list(state.get("warnings", []))
        trace = list(state.get("agent_trace", []))
        trace.append("RAG Knowledge Assistant")

        if state.get("error"):
            return {
                "final_answer": state["error"],
                "active_agent": "Supervisor",
                "sources": [],
                "used_gemini": False,
                "agent_trace": trace,
                "warnings": warnings,
            }

        sources = [
            {
                "scholarship_id": s["id"],
                "title": s["name"],
                "official_url": s["official_url"],
                "source_url": s["source_url"],
                "last_verified_date": s["last_verified_date"],
            }
            for s in matched[:5]
        ]

        lines: list[str] = []
        if intent == "search":
            lines.append(f"Here are **{len(matched)} matching verified scholarship(s)** from the database:\n")
        else:
            lines.append("Here is what I found in the verified scholarship records and retrieved documents:\n")

        for sch in matched[:5]:
            lines.append(f"### {sch['name']} (`{sch['id']}`)")
            lines.append(f"- **Provider:** {sch['provider']}")
            lines.append(f"- **Eligibility Summary:** {sch['eligibility_summary']}")
            lines.append(f"- **Benefits:** {sch['benefits']}")
            lines.append(f"- **Application Process:** {sch['application_process']}")
            lines.append(f"- **Deadline:** {sch['application_deadline']}")
            lines.append(f"- **Official Portal:** {sch['official_url']} | **Source:** {sch['source_url']}\n")

        if chunks:
            lines.append("**Retrieved Knowledge Base Excerpts:**")
            for c in chunks[:2]:
                lines.append(
                    f"- *{c.get('title', 'Guideline')}* (Page {c.get('page', 1)}, Score {c.get('score', 0.0):.2f}): "
                    f"{c.get('text', '')[:240]}..."
                )

        deterministic_answer = "\n".join(lines).strip()
        history_text = "\n".join(
            f"{m.get('role', 'user').title()}: {m.get('content', '')[:180]}"
            for m in state.get("chat_history", [])[-4:]
        )
        rag_context = "\n\n".join(c.get("text", "") for c in chunks[:3])
        gemini_text, err = invoke_gemini_text(
            GENERAL_QA_SYSTEM_PROMPT,
            f"Recent Conversation:\n{history_text or 'None'}\n\n"
            f"Student Question: {query}\n\n"
            f"Verified Records:\n{deterministic_answer}\n\nRAG Snippets:\n{rag_context}",
        )
        if err and err not in warnings:
            warnings.append(err)

        return {
            "final_answer": gemini_text if gemini_text else deterministic_answer,
            "active_agent": "Scholarship Search Agent + RAG" if intent == "search" else "RAG Knowledge Assistant",
            "sources": sources,
            "used_gemini": bool(gemini_text),
            "warnings": warnings,
            "agent_trace": trace,
            "last_scholarship_id": matched[0]["id"] if matched else state.get("last_scholarship_id"),
        }

    def route_after_search(state: AgentState) -> str:
        if state.get("error"):
            return "rag_qa"
        intent = state.get("intent", "general_qa")
        if intent == "eligibility":
            return "eligibility_agent"
        if intent == "documents":
            return "document_agent"
        return "rag_qa"

    workflow = StateGraph(AgentState)
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("search_agent", search_node)
    workflow.add_node("eligibility_agent", eligibility_node)
    workflow.add_node("document_agent", document_node)
    workflow.add_node("rag_qa", rag_qa_node)

    workflow.add_edge(START, "supervisor")
    workflow.add_edge("supervisor", "search_agent")
    workflow.add_conditional_edges(
        "search_agent",
        route_after_search,
        {
            "eligibility_agent": "eligibility_agent",
            "document_agent": "document_agent",
            "rag_qa": "rag_qa",
        },
    )
    workflow.add_edge("eligibility_agent", END)
    workflow.add_edge("document_agent", END)
    workflow.add_edge("rag_qa", END)

    return workflow.compile()


def run_assistant_workflow(
    *,
    user_query: str,
    scholarships: list[dict[str, Any]],
    student_profile: Optional[dict[str, Any]] = None,
    selected_scholarship_id: Optional[str] = None,
    last_scholarship_id: Optional[str] = None,
    chat_history: Optional[list[dict[str, str]]] = None,
    document_summaries: Optional[dict[str, list[dict[str, Any]]]] = None,
    vector_store: Optional[ScholarshipVectorStore] = None,
) -> AssistantResponse:
    """Run the compiled LangGraph workflow and validate the structured response."""
    try:
        graph = build_vidyasetu_graph(
            scholarships=scholarships,
            student_profile=student_profile,
            document_summaries=document_summaries,
            vector_store=vector_store,
        )
        initial_state: AgentState = {
            "user_query": user_query,
            "selected_scholarship_id": selected_scholarship_id,
            "last_scholarship_id": last_scholarship_id,
            "chat_history": chat_history or [],
            "student_profile": student_profile,
            "scholarships": scholarships,
            "document_summaries": document_summaries or {},
            "warnings": [],
            "agent_trace": [],
            "tool_calls_executed": [],
        }
        final_state = graph.invoke(initial_state)

        sources = [SourceReference(**s) for s in final_state.get("sources", [])]
        checklist = [DocumentChecklistItem(**d) for d in final_state.get("document_checklist", [])]
        rag_citations = [
            RAGCitation(
                chunk_id=c.get("chunk_id", ""),
                scholarship_id=c.get("scholarship_id", ""),
                title=c.get("title", "Guideline"),
                page=int(c.get("page", 1)),
                score=float(c.get("score", 0.0)),
                excerpt=str(c.get("text", ""))[:280],
                source_url=str(c.get("source_url", "https://scholarships.gov.in/")),
            )
            for c in final_state.get("retrieved_chunks", [])[:4]
        ]

        return AssistantResponse(
            answer=final_state.get("final_answer", "No response generated."),
            active_agent=final_state.get("active_agent", "Supervisor"),
            intent=final_state.get("intent", "general_qa"),
            sources=sources,
            rag_citations=rag_citations,
            eligibility_assessments=final_state.get("eligibility_assessments", []),
            document_checklist=checklist,
            agent_trace=final_state.get("agent_trace", []),
            tool_calls_executed=final_state.get("tool_calls_executed", []),
            last_scholarship_id=final_state.get("last_scholarship_id"),
            used_gemini=bool(final_state.get("used_gemini", False)),
            warnings=final_state.get("warnings", []),
        )
    except Exception as exc:
        return AssistantResponse(
            answer=(
                "I ran into an unexpected workflow issue while checking your request. "
                "Please try rephrasing your question or verify your profile settings."
            ),
            active_agent="Supervisor (Error Handler)",
            intent="general_qa",
            agent_trace=["Supervisor (Error Handler)"],
            warnings=[f"Handled workflow error safely: {type(exc).__name__}"],
        )
