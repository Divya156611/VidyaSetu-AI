"""
Page 2: Student Profile for VidyaSetu AI.

Implements a calm, beginner-friendly 3-step profile wizard with:
- Optional fields clearly marked and skippable
- Zero collection of Aadhaar numbers, passwords, or bank account details
- Transparent explanation of why eligibility fields are requested + explicit consent
- Accurate Date of Birth & step-switch draft preservation
- Edit Profile and Delete Profile controls backed by SQLite/SQLAlchemy
"""

from __future__ import annotations

from datetime import date
from typing import Any, Optional

import streamlit as st

from data.scholarships_seed import (
    EDUCATION_LEVELS,
    INCOME_RANGE_OPTIONS,
    INDIAN_STATES_AND_UTS,
)
from database.db import get_session
from database.repository import (
    delete_student_profile,
    get_student_profile,
    upsert_student_profile,
)
from database.schemas import StudentProfileInput
from ui.components import render_kpi_card, render_section_header


GENDER_OPTIONS = ["Prefer not to say", "Female", "Male", "Non-binary / Other"]
YEAR_OPTIONS = [
    "Not specified",
    "Class 8 or below",
    "Class 9",
    "Class 10",
    "Class 11",
    "Class 12",
    "1st Year",
    "2nd Year",
    "3rd Year",
    "4th Year / Final Year",
    "Research Scholar",
]
INSTITUTION_TYPES = [
    "Not specified",
    "Government School",
    "Government-Aided School",
    "Private School",
    "Central / State Government College or University",
    "AICTE / UGC Recognized Private Institution",
    "Polytechnic / ITI",
]
CATEGORY_OPTIONS = ["Prefer not to say", "General", "EWS", "OBC", "SC", "ST"]
DISABILITY_OPTIONS = [
    "Prefer not to say",
    "No",
    "Yes — Benchmark Disability (>=40%)",
    "Yes — Less than 40%",
]
MINORITY_OPTIONS = [
    "Prefer not to say",
    "None / Not Applicable",
    "Muslim",
    "Christian",
    "Sikh",
    "Buddhist",
    "Jain",
    "Parsi",
]


def _index_or_zero(options: list[str], value: Optional[str]) -> int:
    if value and value in options:
        return options.index(value)
    return 0


def _parse_saved_dob(raw_dob: Optional[str]) -> date:
    if raw_dob:
        try:
            return date.fromisoformat(raw_dob)
        except ValueError:
            pass
    return date(2006, 1, 1)


def _profile_completeness(profile: dict[str, Any]) -> tuple[int, list[str]]:
    checks = [
        ("state", "State"),
        ("gender", "Gender"),
        ("age", "Age / DOB"),
        ("education_level", "Education Level"),
        ("course_or_degree", "Course / Degree"),
        ("academic_percentage", "Academic Percentage"),
        ("annual_family_income_inr", "Annual Family Income"),
        ("category", "Category"),
        ("disability_status", "Disability Status"),
        ("domicile_state", "Domicile State"),
    ]
    missing = [
        label
        for key, label in checks
        if profile.get(key) in (None, "", "Prefer not to say")
    ]
    pct = int(round(((len(checks) - len(missing)) / len(checks)) * 100))
    return pct, missing


def _render_profile_summary(profile: dict[str, Any]) -> None:
    """Display saved student profile in structured SaaS summary cards."""
    pct, missing_fields = _profile_completeness(profile)
    st.success("Your Student Profile is saved and actively powers deterministic eligibility matching.", icon="✅")

    k1, k2, k3 = st.columns(3)
    with k1:
        render_kpi_card("Profile Completeness", f"{pct}%", f"{len(missing_fields)} optional field(s) skipped")
    with k2:
        render_kpi_card("Education Level", profile.get("education_level") or "—", profile.get("course_or_degree") or "Course not set")
    with k3:
        render_kpi_card("Domicile / State", profile.get("domicile_state") or profile.get("state"), profile.get("income_range_label") or "Income not set")

    st.progress(pct / 100, text=f"Profile Strength: {pct}%")
    if missing_fields:
        st.caption(f"Adding **{', '.join(missing_fields)}** reduces 'More Information Required' results.")

    col1, col2, col3 = st.columns(3)
    with col1:
        with st.container(border=True):
            st.markdown("#### 👤 Personal")
            st.write(f"**Name:** {profile.get('full_name') or 'Skipped (Anonymous)'}")
            st.write(f"**State:** {profile.get('state')}")
            st.write(f"**District:** {profile.get('district') or 'Not provided'}")
            st.write(f"**Age:** {profile.get('age') or 'Not provided'}")
            st.write(f"**Gender:** {profile.get('gender') or 'Not provided'}")

    with col2:
        with st.container(border=True):
            st.markdown("#### 🎓 Education")
            st.write(f"**Level:** {profile.get('education_level')}")
            st.write(f"**Course / Degree:** {profile.get('course_or_degree') or 'Not provided'}")
            st.write(f"**Year of Study:** {profile.get('current_year_of_study') or 'Not provided'}")
            st.write(f"**Institution:** {profile.get('institution_type') or 'Not provided'}")
            score = profile.get("academic_percentage")
            st.write(f"**Score (%):** {f'{score:.1f}%' if score is not None else 'Not provided'}")

    with col3:
        with st.container(border=True):
            st.markdown("#### 📋 Eligibility Criteria")
            st.write(f"**Income Range:** {profile.get('income_range_label') or 'Not provided'}")
            st.write(f"**Category:** {profile.get('category') or 'Not provided'}")
            st.write(f"**Disability Status:** {profile.get('disability_status') or 'Not provided'}")
            st.write(f"**Domicile State:** {profile.get('domicile_state') or profile.get('state')}")
            st.write(f"**Minority Status:** {profile.get('minority_community') or 'Not provided'}")
            st.write(f"**Single Girl Child:** {'Yes' if profile.get('is_single_girl_child') else 'No'}")

    st.divider()
    bcol1, bcol2, bcol3 = st.columns([1.2, 1.3, 1.5])
    with bcol1:
        if st.button("✏️ Edit Profile", type="primary", use_container_width=True):
            st.session_state["profile_draft"] = dict(profile)
            st.session_state["profile_edit_mode"] = True
            st.session_state["profile_step"] = 1
            st.rerun()
    with bcol2:
        if st.button("🔍 Find Matching Scholarships", type="secondary", use_container_width=True):
            st.session_state["current_page"] = "discover"
            st.rerun()
    with bcol3:
        if st.button("🗑️ Clear Saved Profile", type="secondary", use_container_width=True):
            with get_session() as session:
                delete_student_profile(session)
            st.session_state["profile_draft"] = {}
            st.session_state["profile_step"] = 1
            st.session_state["profile_edit_mode"] = True
            st.info("Your profile and saved tracker data have been cleared from local storage.")
            st.rerun()


def render_profile_page() -> None:
    """Render Page 2: Multi-step Student Profile Form."""
    render_section_header(
        "Student Profile",
        "Private, consent-first profile for accurate scholarship matching",
    )

    with get_session() as session:
        existing_profile = get_student_profile(session)

    if "profile_step" not in st.session_state:
        st.session_state["profile_step"] = 1
    if "profile_edit_mode" not in st.session_state:
        st.session_state["profile_edit_mode"] = existing_profile is None
    if "profile_draft" not in st.session_state:
        st.session_state["profile_draft"] = dict(existing_profile) if existing_profile else {}

    if existing_profile and not st.session_state["profile_edit_mode"]:
        _render_profile_summary(existing_profile)
        return

    draft: dict[str, Any] = st.session_state["profile_draft"]
    if existing_profile and not draft:
        draft.update(existing_profile)
        st.session_state["profile_draft"] = draft

    st.info(
        "🔒 **Privacy Promise:** We never ask for Aadhaar numbers, passwords, or bank details. "
        "Fields marked *(Optional)* can be skipped—schemes needing skipped fields will appear as "
        "*'Possibly Eligible — More Information Required'* until provided.",
        icon="🛡️",
    )

    step = st.session_state["profile_step"]
    st.progress(step / 3, text=f"Step {step} of 3")

    step_tabs = st.columns(3)
    step_labels = [
        "1. Personal Info",
        "2. Education Info",
        "3. Eligibility & Consent",
    ]
    for idx, (col, label) in enumerate(zip(step_tabs, step_labels), start=1):
        with col:
            st.button(
                label,
                key=f"step_indicator_{idx}",
                type="primary" if step == idx else "secondary",
                disabled=True,
                use_container_width=True,
            )

    st.markdown("---")

    # ------------------------------------------------------------------
    # STEP 1: Personal Information
    # ------------------------------------------------------------------
    if step == 1:
        with st.container(border=True):
            st.subheader("Step 1: Personal Information")
            c1, c2 = st.columns(2)
            with c1:
                full_name = st.text_input(
                    "Full Name (Optional)",
                    value=draft.get("full_name") or "",
                    placeholder="e.g., Aarav Sharma (or leave blank)",
                )
                state_val = st.selectbox(
                    "Current State / UT *",
                    options=INDIAN_STATES_AND_UTS,
                    index=_index_or_zero(INDIAN_STATES_AND_UTS, draft.get("state") or "Maharashtra"),
                )
                district = st.text_input(
                    "District (Optional)",
                    value=draft.get("district") or "",
                    placeholder="e.g., Pune",
                )
            with c2:
                gender = st.selectbox(
                    "Gender (Optional — used for women-focused schemes like AICTE Pragati)",
                    options=GENDER_OPTIONS,
                    index=_index_or_zero(GENDER_OPTIONS, draft.get("gender")),
                )
                default_age_mode = 1 if draft.get("date_of_birth") else (0 if draft.get("age") else 2)
                age_mode = st.radio(
                    "Age or Date of Birth (Optional)",
                    options=["Enter Age", "Enter Date of Birth", "Skip"],
                    horizontal=True,
                    index=default_age_mode,
                )
                age_val: Optional[int] = draft.get("age")
                dob_val: Optional[str] = draft.get("date_of_birth")
                if age_mode == "Enter Age":
                    age_val = int(
                        st.number_input(
                            "Age (Years)",
                            min_value=5,
                            max_value=65,
                            value=int(draft.get("age") or 19),
                        )
                    )
                    dob_val = None
                elif age_mode == "Enter Date of Birth":
                    dob_picked = st.date_input(
                        "Date of Birth",
                        value=_parse_saved_dob(draft.get("date_of_birth")),
                        min_value=date(1965, 1, 1),
                        max_value=date.today(),
                    )
                    dob_val = dob_picked.isoformat()
                    today = date.today()
                    age_val = today.year - dob_picked.year - (
                        (today.month, today.day) < (dob_picked.month, dob_picked.day)
                    )
                else:
                    age_val = None
                    dob_val = None

        nav1, nav2 = st.columns([3, 1])
        with nav1:
            if existing_profile and st.button("Cancel Editing", use_container_width=False):
                st.session_state["profile_edit_mode"] = False
                st.rerun()
        with nav2:
            if st.button("Next: Education →", type="primary", use_container_width=True):
                draft.update(
                    {
                        "full_name": full_name.strip() or None,
                        "state": state_val,
                        "district": district.strip() or None,
                        "gender": None if gender == "Prefer not to say" else gender,
                        "age": age_val,
                        "date_of_birth": dob_val,
                    }
                )
                st.session_state["profile_draft"] = draft
                st.session_state["profile_step"] = 2
                st.rerun()

    # ------------------------------------------------------------------
    # STEP 2: Education Information
    # ------------------------------------------------------------------
    elif step == 2:
        with st.container(border=True):
            st.subheader("Step 2: Education Information")
            c1, c2 = st.columns(2)
            with c1:
                edu_level = st.selectbox(
                    "Current Education Level *",
                    options=EDUCATION_LEVELS,
                    index=_index_or_zero(EDUCATION_LEVELS, draft.get("education_level") or "Undergraduate (UG)"),
                )
                course = st.text_input(
                    "Course or Degree (Optional)",
                    value=draft.get("course_or_degree") or "",
                    placeholder="e.g., B.Tech Computer Science, B.Sc Physics, Class 11 Science",
                )
                year_study = st.selectbox(
                    "Current Year of Study (Optional)",
                    options=YEAR_OPTIONS,
                    index=_index_or_zero(YEAR_OPTIONS, draft.get("current_year_of_study")),
                )
            with c2:
                inst_type = st.selectbox(
                    "Institution Type (Optional)",
                    options=INSTITUTION_TYPES,
                    index=_index_or_zero(INSTITUTION_TYPES, draft.get("institution_type")),
                )
                default_score_idx = (
                    1
                    if draft.get("academic_score_type") == "CGPA"
                    else (0 if draft.get("academic_percentage") is not None else 2)
                )
                score_mode = st.radio(
                    "Academic Score Format (Optional)",
                    options=["Percentage (%)", "CGPA (out of 10)", "Skip"],
                    horizontal=True,
                    index=default_score_idx,
                )
                pct_val: Optional[float] = draft.get("academic_percentage")
                score_type: Optional[str] = draft.get("academic_score_type")
                if score_mode == "Percentage (%)":
                    pct_val = float(
                        st.number_input(
                            "Last Qualifying Exam Percentage (%)",
                            min_value=0.0,
                            max_value=100.0,
                            value=float(draft.get("academic_percentage") or 75.0),
                            step=0.5,
                        )
                    )
                    score_type = "Percentage"
                elif score_mode == "CGPA (out of 10)":
                    cgpa = float(
                        st.number_input(
                            "CGPA (10-point scale; converted approx. x9.5 for percentage checks)",
                            min_value=0.0,
                            max_value=10.0,
                            value=round(float(draft.get("academic_percentage") or 76.0) / 9.5, 2),
                            step=0.1,
                        )
                    )
                    pct_val = round(min(100.0, cgpa * 9.5), 2)
                    score_type = "CGPA"
                else:
                    pct_val = None
                    score_type = None

                prev_qual = st.text_input(
                    "Previous Academic Qualification (Optional)",
                    value=draft.get("previous_qualification") or "",
                    placeholder="e.g., Class 12 CBSE, Class 10 State Board",
                )

        def _save_step2() -> None:
            draft.update(
                {
                    "education_level": edu_level,
                    "course_or_degree": course.strip() or None,
                    "current_year_of_study": None if year_study == "Not specified" else year_study,
                    "institution_type": None if inst_type == "Not specified" else inst_type,
                    "academic_score_type": score_type,
                    "academic_percentage": pct_val,
                    "previous_qualification": prev_qual.strip() or None,
                }
            )
            st.session_state["profile_draft"] = draft

        b1, _, b2 = st.columns([1, 2, 1])
        with b1:
            if st.button("← Back", use_container_width=True):
                _save_step2()
                st.session_state["profile_step"] = 1
                st.rerun()
        with b2:
            if st.button("Next: Eligibility →", type="primary", use_container_width=True):
                _save_step2()
                st.session_state["profile_step"] = 3
                st.rerun()

    # ------------------------------------------------------------------
    # STEP 3: Eligibility Information & Consent
    # ------------------------------------------------------------------
    else:
        with st.container(border=True):
            st.subheader("Step 3: Eligibility Criteria & Consent")
            with st.expander("Why do we ask for income, category, or disability status?", expanded=True):
                st.markdown(
                    "- **Annual Family Income:** Almost all government merit-cum-means and post-matric schemes have strict income ceilings (e.g., ₹2.5L, ₹4.5L, or ₹8L).\n"
                    "- **Category / Minority Status:** Central and state ministries run dedicated scholarships for SC, ST, OBC, EWS, and notified minority students.\n"
                    "- **Disability Status:** Schemes like AICTE Saksham require >=40% benchmark disability.\n"
                    "- **Storage & Control:** Saved only in your local SQLite database (`data/vidyasetu.db`). You can skip optional fields or clear your profile anytime."
                )

            income_labels = ["Skip / Prefer not to say"] + [lbl for lbl, _ in INCOME_RANGE_OPTIONS]
            income_map = {lbl: val for lbl, val in INCOME_RANGE_OPTIONS}

            c1, c2 = st.columns(2)
            with c1:
                selected_income_label = st.selectbox(
                    "Annual Family Income Range (Optional)",
                    options=income_labels,
                    index=_index_or_zero(income_labels, draft.get("income_range_label")),
                )
                income_inr = income_map.get(selected_income_label)

                category_val = st.selectbox(
                    "Category (Optional — relevant to SC/ST/OBC/EWS schemes)",
                    options=CATEGORY_OPTIONS,
                    index=_index_or_zero(CATEGORY_OPTIONS, draft.get("category")),
                )
                domicile_val = st.selectbox(
                    "Domicile State *",
                    options=INDIAN_STATES_AND_UTS,
                    index=_index_or_zero(
                        INDIAN_STATES_AND_UTS, draft.get("domicile_state") or draft.get("state") or "Maharashtra"
                    ),
                )
            with c2:
                disability_val = st.selectbox(
                    "Disability Status (Optional — relevant to Divyangjan schemes)",
                    options=DISABILITY_OPTIONS,
                    index=_index_or_zero(DISABILITY_OPTIONS, draft.get("disability_status")),
                )
                minority_val = st.selectbox(
                    "Minority Community (Optional — relevant to MoMA schemes)",
                    options=MINORITY_OPTIONS,
                    index=_index_or_zero(MINORITY_OPTIONS, draft.get("minority_community")),
                )
                is_sgc = st.checkbox(
                    "I am a Single Girl Child (relevant to UGC Indira Gandhi SGC scheme)",
                    value=bool(draft.get("is_single_girl_child", False)),
                )
                is_first_gen = st.checkbox(
                    "I am a First-Generation Learner",
                    value=bool(draft.get("is_first_generation_learner", False)),
                )

            st.markdown("---")
            consent = st.checkbox(
                "I understand why these eligibility fields are requested and consent to saving my profile locally in VidyaSetu AI.",
                value=bool(draft.get("consent_given", False)),
            )

        b1, _, b2 = st.columns([1, 1.8, 1.2])
        with b1:
            if st.button("← Back", use_container_width=True):
                draft.update(
                    {
                        "annual_family_income_inr": income_inr,
                        "income_range_label": None
                        if selected_income_label == "Skip / Prefer not to say"
                        else selected_income_label,
                        "category": None if category_val == "Prefer not to say" else category_val,
                        "disability_status": None
                        if disability_val == "Prefer not to say"
                        else disability_val,
                        "domicile_state": domicile_val,
                        "minority_community": None
                        if minority_val in ("Prefer not to say", "None / Not Applicable")
                        else minority_val,
                        "is_single_girl_child": is_sgc,
                        "is_first_generation_learner": is_first_gen,
                        "consent_given": consent,
                    }
                )
                st.session_state["profile_draft"] = draft
                st.session_state["profile_step"] = 2
                st.rerun()
        with b2:
            if st.button("💾 Save Student Profile", type="primary", use_container_width=True):
                try:
                    payload = StudentProfileInput(
                        full_name=draft.get("full_name"),
                        state=draft.get("state") or domicile_val,
                        district=draft.get("district"),
                        age=draft.get("age"),
                        date_of_birth=draft.get("date_of_birth"),
                        gender=draft.get("gender"),
                        education_level=draft.get("education_level") or "Undergraduate (UG)",
                        course_or_degree=draft.get("course_or_degree"),
                        current_year_of_study=draft.get("current_year_of_study"),
                        institution_type=draft.get("institution_type"),
                        academic_score_type=draft.get("academic_score_type"),
                        academic_percentage=draft.get("academic_percentage"),
                        previous_qualification=draft.get("previous_qualification"),
                        annual_family_income_inr=income_inr,
                        income_range_label=None
                        if selected_income_label == "Skip / Prefer not to say"
                        else selected_income_label,
                        category=None if category_val == "Prefer not to say" else category_val,
                        disability_status=None
                        if disability_val == "Prefer not to say"
                        else disability_val,
                        domicile_state=domicile_val,
                        minority_community=None
                        if minority_val in ("Prefer not to say", "None / Not Applicable")
                        else minority_val,
                        is_single_girl_child=is_sgc,
                        is_first_generation_learner=is_first_gen,
                        consent_given=consent,
                    )
                    with get_session() as session:
                        saved = upsert_student_profile(session, payload)
                    st.session_state["profile_draft"] = saved
                    st.session_state["profile_edit_mode"] = False
                    st.success("Profile saved! Redirecting to your summary...")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not save profile: {exc}")
