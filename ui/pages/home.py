"""
Page 1: Home Dashboard for VidyaSetu AI.

Displays the welcome hero section, primary CTA ("Find My Scholarships"),
live KPI tiles, four capability cards, recently added verified scholarships,
and official portal announcements.
"""

from __future__ import annotations

import streamlit as st

from config.settings import (
    APP_HERO_HEADING,
    IMPORTANT_ANNOUNCEMENTS,
    OFFICIAL_PORTALS,
)
from database.db import get_session
from database.repository import (
    get_saved_scholarship_ids,
    get_student_profile,
    list_scholarships,
)
from engine.eligibility import ELIGIBLE_LABEL, evaluate_eligibility
from ui.components import (
    render_announcement_card,
    render_feature_card,
    render_hero_banner,
    render_kpi_card,
    render_scholarship_preview_card,
    render_section_header,
)


def _compute_profile_completeness(student: dict | None) -> int:
    if not student:
        return 0
    key_fields = [
        "state",
        "gender",
        "age",
        "education_level",
        "course_or_degree",
        "academic_percentage",
        "annual_family_income_inr",
        "category",
        "disability_status",
        "domicile_state",
    ]
    filled = sum(1 for f in key_fields if student.get(f) not in (None, "", "Prefer not to say"))
    return int(round((filled / len(key_fields)) * 100))


def render_home_page() -> None:
    """Render the VidyaSetu AI Home Dashboard."""
    render_hero_banner(
        badge_text="🇮🇳 Built for Indian Students · School, UG & PG",
        heading=APP_HERO_HEADING,
        description=(
            "VidyaSetu AI helps you discover verified scholarships across India, understand "
            "exactly why you qualify, prepare required documents, and track every deadline "
            "in one calm, student-friendly workspace."
        ),
    )

    with get_session() as session:
        student = get_student_profile(session)
        scholarships = list_scholarships(session)
        saved_ids = get_saved_scholarship_ids(session)

    # Action Bar
    cta1, cta2, cta3, _ = st.columns([1.35, 1.35, 1.45, 0.85])
    with cta1:
        if st.button("🔍 Find My Scholarships", type="primary", use_container_width=True):
            st.session_state["current_page"] = "discover"
            st.rerun()
    with cta2:
        profile_label = "✏️ Edit Student Profile" if student else "🎓 Set Up Student Profile"
        if st.button(profile_label, type="secondary", use_container_width=True):
            st.session_state["current_page"] = "profile"
            st.rerun()
    with cta3:
        if st.button("✨ Ask AI Assistant", type="secondary", use_container_width=True):
            st.session_state["current_page"] = "assistant"
            st.rerun()

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    # Styled SaaS KPI Strip
    completeness = _compute_profile_completeness(student)
    eligible_count = (
        sum(1 for s in scholarships if evaluate_eligibility(student, s).status == ELIGIBLE_LABEL)
        if student
        else 0
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Verified Schemes", str(len(scholarships)), "Official portal baseline")
    with k2:
        render_kpi_card(
            "Confirmed Matches",
            str(eligible_count) if student else "—",
            "Based on your profile" if student else "Create profile to match",
        )
    with k3:
        render_kpi_card(
            "Profile Strength",
            f"{completeness}%",
            student.get("state") if student else "Not saved yet",
        )
    with k4:
        render_kpi_card("Saved in Tracker", str(len(saved_ids)), "Deadlines & checklists")

    # Core Feature Cards
    render_section_header(
        "How VidyaSetu AI Helps You",
        "Four focused tools to go from discovery to submission",
    )

    features = [
        (
            "🔍",
            "Discover Scholarships",
            "Filter central, state, UGC, and AICTE schemes by state, course, income, and academic level.",
        ),
        (
            "✅",
            "Check Eligibility",
            "Get transparent eligibility checks powered by deterministic rules and clear AI explanations.",
        ),
        (
            "📋",
            "Document Checklist",
            "Know exactly which certificates and mark sheets are required before you open the portal.",
        ),
        (
            "⏰",
            "Application Deadlines",
            "Track upcoming closing dates and keep your planned or submitted applications organized.",
        ),
    ]

    cols = st.columns(4)
    for col, (icon, title, desc) in zip(cols, features):
        with col:
            render_feature_card(icon=icon, title=title, description=desc)

    # Recently Added Scholarships & Important Announcements
    left_col, right_col = st.columns([1.45, 1.0], gap="large")

    with left_col:
        render_section_header(
            "Recently Added Scholarships",
            "Official schemes · verify cycle dates on portal",
        )
        for sch in scholarships[:4]:
            preview = {
                "id": sch["id"],
                "name": sch["name"],
                "provider": sch["provider"],
                "level": ", ".join(sch.get("education_levels", [])),
                "benefit": sch["benefits"],
                "deadline": sch["application_deadline"],
                "official_url": sch["official_url"],
                "source_url": sch["source_url"],
                "last_verified": sch["last_verified_date"],
                "status": sch["application_status"],
            }
            render_scholarship_preview_card(preview)
            c_btn, _ = st.columns([1.3, 2.7])
            with c_btn:
                if st.button(f"View Scheme Details →", key=f"home_open_{sch['id']}", use_container_width=True):
                    st.session_state["selected_scholarship_id"] = sch["id"]
                    st.session_state["current_page"] = "details"
                    st.rerun()

    with right_col:
        render_section_header(
            "Important Announcements",
            "Verified portal guidance",
        )
        for announcement in IMPORTANT_ANNOUNCEMENTS:
            render_announcement_card(announcement)

        with st.expander("🌐 Verified Official Portals", expanded=False):
            for portal in OFFICIAL_PORTALS:
                st.markdown(
                    f"**[{portal['name']}]({portal['url']})** ({portal['authority']})  \n"
                    f"<span style='color:#475569; font-size:0.86rem;'>{portal['summary']}</span>",
                    unsafe_allow_html=True,
                )
