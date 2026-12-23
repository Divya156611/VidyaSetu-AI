"""
Page 6: Application Tracker & Personalized Document Checklist for VidyaSetu AI.

Allows students to:
- Save interesting scholarships
- Mark applications as Planned, In Progress, or Submitted (self-reported after portal confirmation)
- Track upcoming deadlines
- Maintain interactive per-scholarship document checklists with visual progress
- Record progress notes
"""

from __future__ import annotations

import streamlit as st

from database.db import get_session
from database.repository import (
    ALLOWED_TRACKER_STATUSES,
    get_student_profile,
    list_scholarships,
    list_tracked_applications,
    remove_saved_scholarship,
    save_scholarship_for_student,
    update_application_tracker,
    update_document_status,
)
from ui.components import render_kpi_card, render_section_header


def render_tracker_page() -> None:
    """Render Page 6: Application Tracker & Document Checklist."""
    render_section_header(
        "Application Tracker",
        "Track saved schemes, deadlines, progress notes, and document readiness",
    )

    with get_session() as session:
        student = get_student_profile(session)
        all_scholarships = list_scholarships(session)
        tracked = list_tracked_applications(session) if student else []

    if not student:
        st.warning(
            "Create your **Student Profile** first so VidyaSetu AI can securely link your saved "
            "scholarships and document checklists in the local database.",
            icon="🎓",
        )
        if st.button("🎓 Set Up Student Profile", type="primary"):
            st.session_state["current_page"] = "profile"
            st.rerun()
        return

    # Quick Add Scholarship Bar
    tracked_ids = {item["scholarship_id"] for item in tracked}
    untracked = [s for s in all_scholarships if s["id"] not in tracked_ids]
    if untracked:
        with st.expander("➕ Bookmark Another Scholarship to Track", expanded=len(tracked) == 0):
            add_col1, add_col2 = st.columns([3, 1])
            with add_col1:
                sch_map = {s["id"]: f"{s['name']} ({s['id']})" for s in untracked}
                chosen_id = st.selectbox(
                    "Choose a verified scheme",
                    options=list(sch_map.keys()),
                    format_func=lambda x: sch_map[x],
                )
            with add_col2:
                st.write("")
                st.write("")
                if st.button("📌 Add to Tracker", type="primary", use_container_width=True):
                    with get_session() as session:
                        save_scholarship_for_student(session, chosen_id)
                    st.success("Scholarship added to tracker with personalized document checklist!")
                    st.rerun()

    if not tracked:
        st.info(
            "You haven't saved any scholarships yet. Discover schemes on **Find Scholarships** "
            "or add one above to start tracking your documents and deadlines.",
            icon="📌",
        )
        if st.button("🔍 Browse Scholarships", type="primary"):
            st.session_state["current_page"] = "discover"
            st.rerun()
        return

    # Summary KPI Strip
    total_apps = len(tracked)
    planned_cnt = sum(1 for t in tracked if t["status"] == "Planned")
    in_prog_cnt = sum(1 for t in tracked if t["status"] == "In Progress")
    submitted_cnt = sum(1 for t in tracked if t["status"].startswith("Submitted"))
    total_docs = sum(len(t["documents"]) for t in tracked)
    ready_docs = sum(sum(1 for d in t["documents"] if d["is_ready"]) for t in tracked)

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        render_kpi_card("Tracked Schemes", str(total_apps), "Saved in database")
    with m2:
        render_kpi_card("Active Pipeline", str(planned_cnt + in_prog_cnt), f"{planned_cnt} Planned · {in_prog_cnt} In Progress")
    with m3:
        render_kpi_card("Submitted", str(submitted_cnt), "Self-reported on portal")
    with m4:
        render_kpi_card("Documents Ready", f"{ready_docs} / {total_docs}", "Across tracked schemes")

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    st.info(
        "**Important:** VidyaSetu AI does not submit applications on your behalf. Always submit directly "
        "on the official portal and only mark an application as *Submitted* after you confirm submission there.",
        icon="🔒",
    )

    # Upcoming Deadlines Overview
    with st.expander("⏰ Deadline Overview", expanded=True):
        for item in tracked:
            st.markdown(
                f"- **{item['scholarship_name']}** (`{item['status']}`) — "
                f"Deadline: *{item['target_deadline']}* · [Official Portal ↗]({item['official_url']})"
            )

    st.markdown("---")

    # Per-Application Cards
    for item in tracked:
        sch_id = item["scholarship_id"]
        docs = item["documents"]
        docs_done = sum(1 for d in docs if d["is_ready"])
        doc_ratio = (docs_done / len(docs)) if docs else 0.0

        with st.container(border=True):
            top_l, top_r = st.columns([3, 1])
            with top_l:
                st.markdown(f"### {item['scholarship_name']}")
                st.caption(f"{item['provider']} · ID: `{sch_id}` · Status: **{item['status']}**")
            with top_r:
                st.link_button("Official Portal ↗", item["official_url"], use_container_width=True)

            st.progress(doc_ratio, text=f"Document Readiness: {docs_done} of {len(docs)} ready")

            col_form, col_docs = st.columns([1.05, 1.2], gap="large")
            with col_form:
                st.markdown("#### Application Progress")
                status_idx = (
                    ALLOWED_TRACKER_STATUSES.index(item["status"])
                    if item["status"] in ALLOWED_TRACKER_STATUSES
                    else 0
                )
                new_status = st.selectbox(
                    "Status",
                    options=list(ALLOWED_TRACKER_STATUSES),
                    index=status_idx,
                    key=f"status_{sch_id}",
                )
                confirmed = st.checkbox(
                    "I confirm I personally submitted this application on the official portal",
                    value=bool(item["portal_confirmed_by_student"]),
                    key=f"confirm_{sch_id}",
                )
                notes = st.text_area(
                    "Personal Notes (e.g., OTR ID reminder, pending certificate)",
                    value=item["notes"],
                    height=90,
                    key=f"notes_{sch_id}",
                )

                btn_u, btn_d = st.columns(2)
                with btn_u:
                    if st.button("💾 Save Progress", key=f"save_tr_{sch_id}", type="primary", use_container_width=True):
                        try:
                            with get_session() as session:
                                update_application_tracker(
                                    session,
                                    scholarship_id=sch_id,
                                    status=new_status,
                                    notes=notes,
                                    portal_confirmed_by_student=confirmed,
                                )
                            st.success("Tracker updated!")
                            st.rerun()
                        except ValueError as exc:
                            st.error(str(exc))
                with btn_d:
                    if st.button("🗑️ Remove", key=f"del_tr_{sch_id}", use_container_width=True):
                        with get_session() as session:
                            remove_saved_scholarship(session, sch_id)
                        st.info("Removed from tracker.")
                        st.rerun()

            with col_docs:
                st.markdown("#### Document Checklist")
                if not docs:
                    st.caption("No document items recorded for this scheme.")
                for doc in docs:
                    checked = st.checkbox(
                        doc["document_name"],
                        value=bool(doc["is_ready"]),
                        key=f"doc_cb_{doc['id']}",
                        help=doc["purpose"],
                    )
                    if checked != bool(doc["is_ready"]):
                        with get_session() as session:
                            update_document_status(session, doc["id"], checked)
                        st.rerun()
                    if doc["purpose"]:
                        st.caption(f"↳ {doc['purpose']}")
