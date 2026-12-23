"""
Deterministic Eligibility Checking Engine for VidyaSetu AI (Phase 4).

CRITICAL DESIGN RULE:
Eligibility decisions are computed strictly by deterministic Python logic.
The LLM in Phase 5 only explains these verified results—it NEVER overrides or
invents eligibility decisions.

Three official eligibility labels:
1. "Eligible"
2. "Possibly Eligible — More Information Required"
3. "Not Eligible"

Safety Rule: Never show a student as "Eligible" when any required eligibility
field for that scholarship is missing from their profile.
"""

from __future__ import annotations

from typing import Any, Literal, Optional
from pydantic import BaseModel, Field


ELIGIBLE_LABEL = "Eligible"
POSSIBLE_LABEL = "Possibly Eligible — More Information Required"
NOT_ELIGIBLE_LABEL = "Not Eligible"

EligibilityStatus = Literal[
    "Eligible",
    "Possibly Eligible — More Information Required",
    "Not Eligible",
]

FIELD_DISPLAY_NAMES: dict[str, str] = {
    "state": "State of Residence",
    "domicile_state": "Domicile State",
    "gender": "Gender",
    "age": "Age",
    "education_level": "Current Education Level",
    "course_or_degree": "Course or Degree",
    "academic_percentage": "Academic Percentage / CGPA",
    "annual_family_income_inr": "Annual Family Income",
    "category": "Category (General/SC/ST/OBC/EWS)",
    "disability_status": "Disability Status",
    "minority_community": "Minority Community",
    "is_single_girl_child": "Single Girl Child Status",
}


class EligibilityResult(BaseModel):
    """Structured output returned by deterministic eligibility checks."""

    scholarship_id: str
    scholarship_name: str
    status: EligibilityStatus
    matched_criteria: list[str] = Field(default_factory=list)
    failed_criteria: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    explanation: str
    verification_note: str = (
        "Final eligibility and cycle deadlines must always be verified on the official scholarship portal."
    )


def _normalize(value: Optional[str]) -> str:
    return (value or "").strip().lower()


def _matches_course(student_course: str, allowed_courses: list[str]) -> bool:
    """Case-insensitive keyword overlap check for course/stream criteria."""
    sc = _normalize(student_course)
    if not sc:
        return False
    for allowed in allowed_courses:
        token = _normalize(allowed)
        if token in sc or sc in token:
            return True
    return False


def evaluate_eligibility(
    student: Optional[dict[str, Any]],
    scholarship: dict[str, Any],
) -> EligibilityResult:
    """
    Deterministically evaluate whether a student qualifies for a scholarship.

    Args:
        student: Student profile dictionary (or None if profile not yet created).
        scholarship: Scholarship dictionary including nested `criteria`.

    Returns:
        EligibilityResult with strict 3-state label and breakdown.
    """
    sch_id = scholarship["id"]
    sch_name = scholarship["name"]
    criteria = scholarship.get("criteria", {})

    if not student:
        required_fields = criteria.get("required_profile_fields", ["education_level", "annual_family_income_inr"])
        missing_labels = [FIELD_DISPLAY_NAMES.get(f, f) for f in required_fields]
        return EligibilityResult(
            scholarship_id=sch_id,
            scholarship_name=sch_name,
            status=POSSIBLE_LABEL,
            missing_information=missing_labels,
            explanation=(
                "Complete your Student Profile so VidyaSetu AI can check your education level, "
                "income, state, and category against this scheme's criteria."
            ),
        )

    matched: list[str] = []
    failed: list[str] = []
    missing: list[str] = []

    def add_missing(field_key: str) -> None:
        label = FIELD_DISPLAY_NAMES.get(field_key, field_key)
        if label not in missing:
            missing.append(label)

    # 1. Education level check
    allowed_levels: list[str] = criteria.get("allowed_education_levels", [])
    student_level = student.get("education_level")
    if allowed_levels:
        if not student_level:
            add_missing("education_level")
        elif any(_normalize(student_level) == _normalize(lvl) for lvl in allowed_levels):
            matched.append(f"Education level matches ({student_level}).")
        else:
            failed.append(
                f"Education level '{student_level}' is outside allowed levels: {', '.join(allowed_levels)}."
            )

    # 2. State / Domicile check
    allowed_states: list[str] = criteria.get("allowed_states", [])
    student_domicile = student.get("domicile_state") or student.get("state")
    if allowed_states:
        if not student_domicile:
            add_missing("domicile_state")
        elif any(_normalize(student_domicile) == _normalize(st) for st in allowed_states):
            matched.append(f"Domicile/State matches ({student_domicile}).")
        else:
            failed.append(
                f"Requires domicile in {', '.join(allowed_states)} (your profile shows {student_domicile})."
            )
    elif student_domicile:
        matched.append(f"Open across India (your state: {student_domicile}).")

    # 3. Gender check
    allowed_genders: list[str] = criteria.get("allowed_genders", [])
    student_gender = student.get("gender")
    if allowed_genders:
        if not student_gender or _normalize(student_gender) == "prefer not to say":
            add_missing("gender")
        elif any(_normalize(student_gender) == _normalize(g) for g in allowed_genders):
            matched.append(f"Gender requirement satisfied ({student_gender}).")
        else:
            failed.append(f"Scheme is restricted to {', '.join(allowed_genders)} applicants.")

    # 4. Category check
    allowed_categories: list[str] = criteria.get("allowed_categories", [])
    student_category = student.get("category")
    if allowed_categories:
        if not student_category or _normalize(student_category) == "prefer not to say":
            add_missing("category")
        elif any(_normalize(student_category) == _normalize(cat) for cat in allowed_categories):
            matched.append(f"Category matches ({student_category}).")
        else:
            failed.append(
                f"Restricted to category {', '.join(allowed_categories)} (profile category: {student_category})."
            )

    # 5. Annual family income check
    max_income: Optional[int] = criteria.get("max_annual_income_inr")
    student_income: Optional[int] = student.get("annual_family_income_inr")
    if max_income is not None:
        if student_income is None:
            add_missing("annual_family_income_inr")
        elif student_income <= max_income:
            matched.append(
                f"Annual family income (₹{student_income:,}) is within ceiling (₹{max_income:,})."
            )
        else:
            failed.append(
                f"Annual family income (₹{student_income:,}) exceeds ceiling of ₹{max_income:,}."
            )

    # 6. Academic percentage check
    min_pct: Optional[float] = criteria.get("min_percentage")
    student_pct: Optional[float] = student.get("academic_percentage")
    if min_pct is not None:
        if student_pct is None:
            add_missing("academic_percentage")
        elif student_pct >= min_pct:
            matched.append(f"Academic score ({student_pct:.1f}%) meets minimum ({min_pct:.1f}%).")
        else:
            failed.append(f"Academic score ({student_pct:.1f}%) is below minimum {min_pct:.1f}%.")

    # 7. Course / stream check
    allowed_courses: list[str] = criteria.get("allowed_courses", [])
    student_course = student.get("course_or_degree")
    if allowed_courses:
        if not student_course:
            add_missing("course_or_degree")
        elif _matches_course(student_course, allowed_courses):
            matched.append(f"Course/stream matches ({student_course}).")
        else:
            failed.append(
                f"Course '{student_course}' does not match technical/professional courses ({', '.join(allowed_courses[:4])}...)."
            )

    # 8. Disability check
    if criteria.get("requires_disability"):
        disability = _normalize(student.get("disability_status"))
        if not disability or disability == "prefer not to say":
            add_missing("disability_status")
        elif "yes" in disability or "40%" in disability or "benchmark" in disability:
            matched.append("Benchmark disability requirement met (>=40%).")
        else:
            failed.append("Scheme requires >=40% benchmark disability.")

    # 9. Single girl child check
    if criteria.get("requires_single_girl_child"):
        if student.get("is_single_girl_child") is True:
            matched.append("Single Girl Child status confirmed.")
        elif _normalize(student_gender) == "male":
            failed.append("Scheme is exclusively for Single Girl Child applicants.")
        else:
            add_missing("is_single_girl_child")

    # 10. Minority community check
    required_minority: list[str] = criteria.get("required_minority", [])
    student_minority = student.get("minority_community")
    if required_minority:
        if not student_minority or _normalize(student_minority) == "prefer not to say":
            add_missing("minority_community")
        elif any(_normalize(student_minority) == _normalize(m) for m in required_minority):
            matched.append(f"Notified minority community matches ({student_minority}).")
        else:
            failed.append(
                f"Restricted to notified minority communities ({', '.join(required_minority)})."
            )

    # 11. Age check
    min_age: Optional[int] = criteria.get("min_age")
    max_age: Optional[int] = criteria.get("max_age")
    student_age: Optional[int] = student.get("age")
    if min_age is not None or max_age is not None:
        if student_age is None:
            add_missing("age")
        else:
            age_ok = True
            if min_age is not None and student_age < min_age:
                failed.append(f"Age {student_age} is below minimum age {min_age}.")
                age_ok = False
            if max_age is not None and student_age > max_age:
                failed.append(f"Age {student_age} exceeds maximum age limit of {max_age}.")
                age_ok = False
            if age_ok:
                matched.append(f"Age ({student_age}) satisfies scheme age criteria.")

    # 12. Ensure any explicit required_profile_fields missing are flagged
    for req_field in criteria.get("required_profile_fields", []):
        val = student.get(req_field)
        if val is None or val == "" or _normalize(str(val)) == "prefer not to say":
            add_missing(req_field)

    # Final deterministic decision (Not Eligible takes precedence over Missing Info;
    # Missing Info ALWAYS prevents "Eligible")
    if failed:
        status: EligibilityStatus = NOT_ELIGIBLE_LABEL
        explanation = "You do not currently meet one or more mandatory criteria: " + " ".join(failed)
    elif missing:
        status = POSSIBLE_LABEL
        explanation = (
            "You match the criteria checked so far, but more information is needed before confirming "
            f"eligibility: {', '.join(missing)}."
        )
    else:
        status = ELIGIBLE_LABEL
        explanation = (
            "All checked profile criteria match this scheme's baseline requirements. "
            "Verify current cycle dates and specific institutional rules on the official portal."
        )

    return EligibilityResult(
        scholarship_id=sch_id,
        scholarship_name=sch_name,
        status=status,
        matched_criteria=matched,
        failed_criteria=failed,
        missing_information=missing,
        explanation=explanation,
    )
