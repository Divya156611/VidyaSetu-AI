"""
Pydantic structured output schemas and LangGraph state definition for VidyaSetu AI.
"""

from __future__ import annotations

from typing import Any, Literal, Optional, TypedDict
from pydantic import BaseModel, Field


RouteIntent = Literal["search", "eligibility", "documents", "general_qa"]


class SourceReference(BaseModel):
    """Citation linking factual scholarship statements back to verified sources."""

    scholarship_id: str
    title: str
    official_url: str
    source_url: str
    last_verified_date: str


class RAGCitation(BaseModel):
    """Retrieved ChromaDB guideline snippet with similarity score and page number."""

    chunk_id: str
    scholarship_id: str
    title: str
    page: int = 1
    score: float = 0.0
    excerpt: str
    source_url: str


class SupervisorRoute(BaseModel):
    """Structured routing decision produced by the Supervisor node."""

    intent: RouteIntent = Field(
        description="Primary intent: 'search', 'eligibility', 'documents', or 'general_qa'."
    )
    target_scholarship_id: Optional[str] = Field(
        default=None,
        description="Exact scholarship ID if the student asked about a specific scheme or follow-up.",
    )
    search_keywords: str = Field(
        default="",
        description="Extracted keywords for filtering or vector search.",
    )
    reasoning: str = Field(
        default="",
        description="Short explanation of why the Supervisor selected this route.",
    )


class SearchAgentOutput(BaseModel):
    """Structured output from Agent 1: Scholarship Search Agent."""

    matched_scholarship_ids: list[str] = Field(default_factory=list)
    summary: str
    applied_filters: dict[str, str] = Field(default_factory=dict)


class EligibilityAgentOutput(BaseModel):
    """Structured output from Agent 2: Eligibility Agent."""

    assessments: list[dict[str, Any]] = Field(default_factory=list)
    summary: str


class DocumentChecklistItem(BaseModel):
    """Single personalized document requirement and readiness status."""

    document_name: str
    purpose: str
    status: Literal["Ready", "Missing / Pending", "Not Yet Tracked"]


class DocumentAgentOutput(BaseModel):
    """Structured output from Agent 3: Document Assistant Agent."""

    scholarship_id: Optional[str] = None
    scholarship_name: Optional[str] = None
    checklist: list[DocumentChecklistItem] = Field(default_factory=list)
    summary: str


class AssistantResponse(BaseModel):
    """Validated final response returned to the Streamlit AI Assistant UI."""

    answer: str
    active_agent: str
    intent: RouteIntent
    sources: list[SourceReference] = Field(default_factory=list)
    rag_citations: list[RAGCitation] = Field(default_factory=list)
    eligibility_assessments: list[dict[str, Any]] = Field(default_factory=list)
    document_checklist: list[DocumentChecklistItem] = Field(default_factory=list)
    agent_trace: list[str] = Field(default_factory=list)
    tool_calls_executed: list[str] = Field(default_factory=list)
    last_scholarship_id: Optional[str] = None
    used_gemini: bool = False
    warnings: list[str] = Field(default_factory=list)


class AgentState(TypedDict, total=False):
    """Shared LangGraph workflow state passed between Supervisor and Agents."""

    user_query: str
    selected_scholarship_id: Optional[str]
    last_scholarship_id: Optional[str]
    chat_history: list[dict[str, str]]
    student_profile: Optional[dict[str, Any]]
    scholarships: list[dict[str, Any]]
    document_summaries: dict[str, list[dict[str, Any]]]

    # Routing & Agent Outputs
    intent: RouteIntent
    target_scholarship_id: Optional[str]
    search_keywords: str
    route_reasoning: str
    matched_scholarships: list[dict[str, Any]]
    retrieved_chunks: list[dict[str, Any]]
    eligibility_assessments: list[dict[str, Any]]
    document_checklist: list[dict[str, Any]]

    # Observability & Final validated output
    agent_trace: list[str]
    tool_calls_executed: list[str]
    final_answer: str
    active_agent: str
    sources: list[dict[str, Any]]
    used_gemini: bool
    warnings: list[str]
    error: Optional[str]
