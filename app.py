"""
Main Streamlit entry point for VidyaSetu AI.

Initializes the SQLite/PostgreSQL-ready database, seeds verified Indian
scholarship records, renders the branded SaaS sidebar navigation, and routes
cleanly across all 6 application pages.

Run with:
    streamlit run app.py
"""

from __future__ import annotations

import html
import streamlit as st

from config.settings import APP_NAME, APP_VERSION, PAGES
from data.scholarships_seed import VERIFIED_SCHOLARSHIPS
from database.db import get_session, init_db
from database.repository import (
    get_saved_scholarship_ids,
    get_student_profile,
    list_scholarships,
    upsert_scholarships,
)
from ui.components import render_brand_header
from ui.pages.assistant import render_assistant_page
from ui.pages.details import render_details_page
from ui.pages.discover import render_discover_page
from ui.pages.home import render_home_page
from ui.pages.profile import render_profile_page
from ui.pages.tracker import render_tracker_page
from ui.styles import inject_custom_styles


def bootstrap_application_data() -> None:
    """Create database tables and seed verified scholarships if empty."""
    init_db()
    with get_session() as session:
        existing = list_scholarships(session)
        if len(existing) < len(VERIFIED_SCHOLARSHIPS):
            upsert_scholarships(session, VERIFIED_SCHOLARSHIPS)


def configure_page() -> None:
    """Configure Streamlit page metadata and initial session state."""
    st.set_page_config(
        page_title=f"{APP_NAME} — Scholarship Discovery & Eligibility Assistant",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "home"


def render_sidebar() -> str:
    """Render the navigation sidebar and return the active page ID."""
    with st.sidebar:
        render_brand_header(APP_NAME, APP_VERSION)

        st.markdown(
            "<div style='font-size:0.72rem; font-weight:700; color:#64748B; "
            "text-transform:uppercase; letter-spacing:0.06em; margin-bottom:0.45rem;'>"
            "Workspace</div>",
            unsafe_allow_html=True,
        )

        active_id = st.session_state.get("current_page", "home")

        for page in PAGES:
            is_active = page["id"] == active_id
            btn_type = "primary" if is_active else "secondary"
            label = f"{page['icon']}  {page['label']}"
            if st.button(
                label,
                key=f"nav_{page['id']}",
                type=btn_type,
                use_container_width=True,
            ):
                st.session_state["current_page"] = page["id"]
                st.rerun()

        st.divider()

        with get_session() as session:
            student = get_student_profile(session)
            saved_count = len(get_saved_scholarship_ids(session))

        if student:
            display_name = html.escape(student.get("full_name") or "Student")
            level = html.escape(student.get("education_level") or "")
            state = html.escape(student.get("state") or "")
            st.markdown(
                f"""
                <div class="vs-sidebar-profile">
                    <div style="font-size:0.73rem; font-weight:700; color:#4F46E5; text-transform:uppercase; letter-spacing:0.04em;">Active Profile</div>
                    <div style="font-weight:700; color:#0F172A; font-size:0.94rem; margin-top:0.15rem;">{display_name}</div>
                    <div style="font-size:0.8rem; color:#475569; margin-top:0.1rem;">{level} · {state}</div>
                    <div style="font-size:0.78rem; color:#64748B; margin-top:0.3rem;">📌 {saved_count} saved in tracker</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.caption("No profile saved yet. Open **Student Profile** to unlock exact eligibility matching.")

        st.info(
            "**Privacy First:** Never asks for Aadhaar numbers, passwords, or bank details.",
            icon="🔒",
        )

    return st.session_state["current_page"]


def main() -> None:
    """Main application router."""
    configure_page()
    bootstrap_application_data()
    inject_custom_styles()
    active_page = render_sidebar()

    page_routes = {
        "home": render_home_page,
        "profile": render_profile_page,
        "discover": render_discover_page,
        "details": render_details_page,
        "assistant": render_assistant_page,
        "tracker": render_tracker_page,
    }

    renderer = page_routes.get(active_page, render_home_page)
    renderer()


if __name__ == "__main__":
    main()
