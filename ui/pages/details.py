"""
Page 4: Scholarship Details for VidyaSetu AI.

Displays complete verified scheme details, source citations, required documents,
and a dedicated "Check My Eligibility" button that runs the deterministic
eligibility engine and explains matched, failed, and missing criteria.
"""

from __future__ import annotations

import streamlit as st

from database.db import get_session
from database.repository import (
    DOCUMENT_PURPOSES,
    get_saved_scholarship_ids,
    get_scholarship_by_id,
    get_student_profile,
    list_scholarships,
    save_scholarship_for_student,
)
from engine.eligibility import (
    ELIGIBLE_LABEL,
    NOT_ELIGIBLE_LABEL,
    evaluate_eligibility,
)
from ui.components import render_kpi_card, render_section_header


def render_details_page() -> None:
    """Render Page 4: Detailed Scholarship View & Deterministic Eligibility Check."""
    render_section_header(
        "Scholarship Details",
        "Complete scheme rules, official source metadata, and deterministic eligibility check",
    )

    with get_session() as session:
        all_scholarships = list_scholarships(session)
        student = get_student_profile(session)
        saved_ids = get_saved_scholarship_ids(session)

    if not all_scholarships:
        st.warning("No scholarships found in the database.")
        return

    id_to_name = {s["id"]: f"{s['name']} ({s['id']})" for s in all_scholarships}
    all_ids = [s["id"] for s in all_scholarships]
    current_id = st.session_state.get("selected_scholarship_id")
    if current_id not in all_ids:
        current_id = all_ids[0]

    selected_id = st.selectbox(
        "Select a Scholarship Scheme",
        options=all_ids,
        index=all_ids.index(current_id),
        format_func=lambda sid: id_to_name[sid],
    )
    st.session_state["selected_scholarship_id"] = selected_id

    with get_session() as session:
        sch = get_scholarship_by_id(session, selected_id)

    if not sch:
        st.error("Selected scholarship could not be loaded.")
        return

    crit = sch.get("criteria", {})

    with st.container(border=True):
        st.markdown(f"## {sch['name']}")
        st.caption(
            f"**Provider:** {sch['provider']}  |  **ID:** `{sch['id']}`  |  "
            f"**Type:** {sch['scholarship_type']}  |  **Last Verified:** {sch['last_verified_date']}"
        )

        # Primary Actions Row
        a1, a2, a3, a4 = st.columns([1.3, 1.3, 1.3, 1.1])
        with a1:
            check_clicked = st.button("✅ Check My Eligibility", type="primary", use_container_width=True)
        with a2:
            if student is None:
                if st.button("🎓 Create Profile to Save", use_container_width=True):
                    st.session_state["current_page"] = "profile"
                    st.rerun()
            elif sch["id"] in saved_ids:
                st.button("📌 Saved in Tracker", disabled=True, use_container_width=True)
            else:
                if st.button("📌 Save to Tracker", use_container_width=True):
                    with get_session() as session:
                        save_scholarship_for_student(session, sch["id"])
                    st.success("Saved to your Application Tracker!")
                    st.rerun()
        with a3:
            if st.button("✨ Ask AI Assistant", use_container_width=True):
                st.session_state["assistant_focus_scholarship_id"] = sch["id"]
                st.session_state["current_page"] = "assistant"
                st.rerun()
        with a4:
            st.link_button("Official Portal ↗", sch["official_url"], use_container_width=True)

    # Key Requirement KPI Strip
    min_pct = crit.get("min_percentage")
    max_inc = crit.get("max_annual_income_inr")
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Education Scope", ", ".join(sch.get("education_levels", [])) or "All", sch["scholarship_type"])
    with k2:
        render_kpi_card("Academic Cutoff", f"{min_pct:.0f}%+" if min_pct else "Pass Exam", "Verify board percentile")
    with k3:
        render_kpi_card("Income Ceiling", f"₹{max_inc:,}" if max_inc else "Check Portal", "Annual family income")
    with k4:
        render_kpi_card("State / Domicile", sch["state_scope"], sch["application_status"])

    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

    # Eligibility Check Results
    if check_clicked:
        st.session_state[f"checked_{sch['id']}"] = True

    if st.session_state.get(f"checked_{sch['id']}"):
        res = evaluate_eligibility(student, sch)
        with st.container(border=True):
            st.markdown("### Deterministic Eligibility Assessment")
            if res.status == ELIGIBLE_LABEL:
                st.success(f"**Status: {res.status}**\n\n{res.explanation}")
            elif res.status == NOT_ELIGIBLE_LABEL:
                st.error(f"**Status: {res.status}**\n\n{res.explanation}")
            else:
                st.warning(f"**Status: {res.status}**\n\n{res.explanation}")

            col_m, col_f, col_miss = st.columns(3)
            with col_m:
                st.markdown("**Matched Criteria**")
                if res.matched_criteria:
                    for item in res.matched_criteria:
                        st.markdown(f"- ✅ {item}")
                else:
                    st.caption("None evaluated yet.")
            with col_f:
                st.markdown("**Unmet Criteria**")
                if res.failed_criteria:
                    for item in res.failed_criteria:
                        st.markdown(f"- ❌ {item}")
                else:
                    st.caption("No conflicts found.")
            with col_miss:
                st.markdown("**Missing Profile Information**")
                if res.missing_information:
                    for item in res.missing_information:
                        st.markdown(f"- ⚠️ {item}")
                else:
                    st.caption("All required fields provided.")
            st.caption(res.verification_note)

    # Detailed Breakdown Sections
    left, right = st.columns([1.35, 1.0], gap="large")
    with left:
        with st.container(border=True):
            st.markdown("### Scheme Description")
            st.write(sch["description"])

            st.markdown("### Eligibility Conditions")
            st.write(sch["eligibility_summary"])
            if crit.get("notes"):
                st.info(crit["notes"], icon="ℹ️")

            st.markdown("### Benefits & Financial Assistance")
            st.write(sch["benefits"])

            st.markdown("### How to Apply")
            st.markdown(sch["application_process"].replace("\n", "  \n"))

    with right:
        with st.container(border=True):
            st.markdown("### Key Dates & Official Sources")
            st.write(f"**Last Date / Deadline:** {sch['application_deadline']}")
            st.write(f"**Application Status:** {sch['application_status']}")
            st.write(f"**Official Website:** [{sch['official_url']}]({sch['official_url']})")
            st.write(f"**Official Source:** [{sch['source_url']}]({sch['source_url']})")
            st.write(f"**Last Verified Date:** {sch['last_verified_date']}")
            st.write(f"**Data Origin:** {sch['data_origin']}")

        with st.container(border=True):
            st.markdown("### Required Documents")
            for doc in sch.get("required_documents", []):
                purpose = DOCUMENT_PURPOSES.get(doc, "Verify on official portal checklist.")
                st.markdown(
                    f"- **{doc}**  \n"
                    f"<span style='color:#64748B; font-size:0.84rem;'>{purpose}</span>",
                    unsafe_allow_html=True,
                )
