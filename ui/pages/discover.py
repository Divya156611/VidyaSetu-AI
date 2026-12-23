"""
Page 3: Find Scholarships for VidyaSetu AI.

Clean SaaS discovery workspace with primary search bar, collapsible advanced
filters, KPI summary strip, and deterministic 3-tier eligibility badges.
"""

from __future__ import annotations

import html
import streamlit as st

from data.scholarships_seed import (
    EDUCATION_LEVELS,
    INCOME_RANGE_OPTIONS,
    INDIAN_STATES_AND_UTS,
)
from database.db import get_session
from database.repository import (
    get_saved_scholarship_ids,
    get_student_profile,
    list_scholarships,
    save_scholarship_for_student,
)
from engine.eligibility import (
    ELIGIBLE_LABEL,
    NOT_ELIGIBLE_LABEL,
    POSSIBLE_LABEL,
    EligibilityResult,
)
from engine.search import evaluate_all_scholarships, filter_scholarships
from ui.components import render_kpi_card, render_section_header


def _eligibility_badge_html(status: str) -> str:
    if status == ELIGIBLE_LABEL:
        return '<span class="vs-badge vs-badge-eligible">✅ Eligible</span>'
    if status == POSSIBLE_LABEL:
        return '<span class="vs-badge vs-badge-verify">⚠️ Possibly Eligible — More Info Required</span>'
    return '<span class="vs-badge vs-badge-not">❌ Not Eligible</span>'


def _render_discovery_card(
    sch: dict,
    elig: EligibilityResult,
    is_saved: bool,
    has_profile: bool,
) -> None:
    name = html.escape(sch["name"])
    provider = html.escape(sch["provider"])
    benefits = html.escape(sch["benefits"])
    levels = html.escape(", ".join(sch.get("education_levels", [])))
    summary = html.escape(sch["eligibility_summary"])
    deadline = html.escape(sch["application_deadline"])
    official_url = html.escape(sch["official_url"], quote=True)
    sch_type = html.escape(sch["scholarship_type"])
    scope = html.escape(sch["state_scope"])
    badge_html = _eligibility_badge_html(elig.status)

    missing_note = ""
    if elig.missing_information:
        missing_text = html.escape(", ".join(elig.missing_information))
        missing_note = (
            f"<div style='margin-top:0.5rem; font-size:0.82rem; color:#92400E; "
            f"background:#FFFBEB; padding:0.45rem 0.7rem; border-radius:8px; border:1px solid #FDE68A;'>"
            f"<strong>Missing Profile Info:</strong> {missing_text}</div>"
        )

    st.markdown(
        f"""
        <div class="vs-sch-card">
            <div class="vs-sch-top">
                <div>
                    <div class="vs-sch-name">{name}</div>
                    <div class="vs-sch-provider">{provider} · <span class="vs-badge vs-badge-info">{sch_type} · {scope}</span></div>
                </div>
                {badge_html}
            </div>
            <p style="font-size:0.89rem; color:#334155; margin:0.35rem 0 0.75rem 0; line-height:1.52;">{summary}</p>
            <div class="vs-meta-grid">
                <div>
                    <div class="vs-meta-label">Education Level</div>
                    <div class="vs-meta-value">{levels}</div>
                </div>
                <div>
                    <div class="vs-meta-label">Benefits</div>
                    <div class="vs-meta-value">{benefits}</div>
                </div>
                <div>
                    <div class="vs-meta-label">Application Deadline</div>
                    <div class="vs-meta-value">{deadline}</div>
                </div>
            </div>
            {missing_note}
            <div style="margin-top:0.6rem; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                <span style="font-size:0.78rem; color:#64748B;">ID: {html.escape(sch['id'])} · Verified: {html.escape(sch['last_verified_date'])}</span>
                <a class="vs-link" href="{official_url}" target="_blank" rel="noopener noreferrer">Official Application Portal ↗</a>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    b1, b2, b3, _ = st.columns([1.15, 1.25, 1.15, 1.45])
    with b1:
        if st.button("📄 View Details", key=f"view_{sch['id']}", use_container_width=True):
            st.session_state["selected_scholarship_id"] = sch["id"]
            st.session_state["current_page"] = "details"
            st.rerun()
    with b2:
        if not has_profile:
            if st.button("🎓 Profile to Save", key=f"prof_{sch['id']}", type="secondary", use_container_width=True):
                st.session_state["current_page"] = "profile"
                st.rerun()
        elif is_saved:
            st.button("✅ Saved in Tracker", key=f"saved_{sch['id']}", disabled=True, use_container_width=True)
        else:
            if st.button("📌 Save to Tracker", key=f"save_{sch['id']}", type="secondary", use_container_width=True):
                with get_session() as session:
                    save_scholarship_for_student(session, sch["id"])
                st.toast(f"Saved '{sch['name']}' to your Application Tracker!")
                st.rerun()
    with b3:
        if st.button("✨ Ask AI", key=f"ask_{sch['id']}", type="secondary", use_container_width=True):
            st.session_state["assistant_focus_scholarship_id"] = sch["id"]
            st.session_state["current_page"] = "assistant"
            st.rerun()


def render_discover_page() -> None:
    """Render Page 3: Find Scholarships."""
    render_section_header(
        "Find Scholarships",
        "Filter verified schemes and check deterministic eligibility",
    )

    with get_session() as session:
        scholarships = list_scholarships(session)
        student = get_student_profile(session)
        saved_ids = get_saved_scholarship_ids(session)

    if not student:
        st.warning(
            "No Student Profile saved yet. Complete your profile to unlock exact **Eligible** "
            "matches and eliminate missing-information warnings.",
            icon="🎓",
        )
        if st.button("🎓 Set Up Student Profile Now", type="primary"):
            st.session_state["current_page"] = "profile"
            st.rerun()

    # Primary Search Bar + Quick Filters
    with st.container(border=True):
        r1c1, r1c2, r1c3, r1c4 = st.columns([1.8, 1.0, 1.0, 1.0])
        with r1c1:
            query = st.text_input(
                "Search Schemes",
                placeholder="Search by keyword, course, AICTE, UGC, Post-Matric...",
                key="disc_query",
            )
        with r1c2:
            state_options = ["All"] + INDIAN_STATES_AND_UTS
            default_state = student.get("domicile_state") or student.get("state") if student else "All"
            state_idx = state_options.index(default_state) if default_state in state_options else 0
            state_filter = st.selectbox("State / Domicile", options=state_options, index=state_idx, key="disc_state")
        with r1c3:
            edu_options = ["All"] + EDUCATION_LEVELS
            default_edu = student.get("education_level") if student else "All"
            edu_idx = edu_options.index(default_edu) if default_edu in edu_options else 0
            edu_filter = st.selectbox("Education Level", options=edu_options, index=edu_idx, key="disc_edu")
        with r1c4:
            elig_filter = st.selectbox(
                "Eligibility Match",
                options=["All", ELIGIBLE_LABEL, POSSIBLE_LABEL, NOT_ELIGIBLE_LABEL],
                key="disc_elig",
            )

        with st.expander("🎛️ Advanced Filters (Course, Income, Category, Provider)", expanded=False):
            r2c1, r2c2, r2c3, r2c4 = st.columns(4)
            with r2c1:
                course_filter = st.text_input("Course / Stream", placeholder="e.g., Engineering, B.Sc", key="disc_course")
            with r2c2:
                income_opts = ["Any Income"] + [lbl for lbl, _ in INCOME_RANGE_OPTIONS]
                income_map = {lbl: val for lbl, val in INCOME_RANGE_OPTIONS}
                sel_income = st.selectbox("Annual Family Income", options=income_opts, key="disc_income")
                max_income_val = income_map.get(sel_income)
            with r2c3:
                cat_filter = st.selectbox("Category", options=["All", "General", "EWS", "OBC", "SC", "ST"], key="disc_cat")
            with r2c4:
                sch_types = ["All"] + sorted({s["scholarship_type"] for s in scholarships})
                type_filter = st.selectbox("Scholarship Type", options=sch_types, key="disc_type")

            r3c1, r3c2 = st.columns(2)
            with r3c1:
                statuses = ["All"] + sorted({s["application_status"] for s in scholarships})
                status_filter = st.selectbox("Application Status", options=statuses, key="disc_status")
            with r3c2:
                providers = ["All"] + sorted({s["provider"] for s in scholarships})
                provider_filter = st.selectbox("Scholarship Provider", options=providers, key="disc_provider")

    filtered = filter_scholarships(
        scholarships,
        query=query,
        state=state_filter,
        education_level=edu_filter,
        course=course_filter,
        max_income_inr=max_income_val,
        category=cat_filter,
        scholarship_type=type_filter,
        application_status=status_filter,
        provider=provider_filter,
    )

    evaluated = evaluate_all_scholarships(student, filtered)
    if elig_filter != "All":
        evaluated = [(s, e) for s, e in evaluated if e.status == elig_filter]

    cnt_elig = sum(1 for _, e in evaluated if e.status == ELIGIBLE_LABEL)
    cnt_poss = sum(1 for _, e in evaluated if e.status == POSSIBLE_LABEL)
    cnt_not = sum(1 for _, e in evaluated if e.status == NOT_ELIGIBLE_LABEL)

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_kpi_card("Matching Schemes", str(len(evaluated)), "Filtered catalog")
    with m2:
        render_kpi_card("Eligible", str(cnt_elig), "All criteria met")
    with m3:
        render_kpi_card("More Info Needed", str(cnt_poss), "Missing profile fields")
    with m4:
        render_kpi_card("Not Eligible", str(cnt_not), "Criteria mismatch")

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    if not evaluated:
        st.info(
            "No scholarships matched your current filters. Try setting State or Eligibility Match to **All**.",
            icon="🔍",
        )
        return

    for sch, elig in evaluated:
        _render_discovery_card(
            sch=sch,
            elig=elig,
            is_saved=sch["id"] in saved_ids,
            has_profile=student is not None,
        )
