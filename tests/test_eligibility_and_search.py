"""
Unit tests for Phases 3 & 4: Deterministic eligibility engine and Pandas search filtering.
"""

from __future__ import annotations

from data.scholarships_seed import VERIFIED_SCHOLARSHIPS
from engine.eligibility import (
    ELIGIBLE_LABEL,
    NOT_ELIGIBLE_LABEL,
    POSSIBLE_LABEL,
    evaluate_eligibility,
)
from engine.search import filter_scholarships


def _get_scheme(sch_id: str) -> dict:
    return next(s for s in VERIFIED_SCHOLARSHIPS if s["id"] == sch_id)


def test_missing_information_never_returns_eligible() -> None:
    """Safety rule: missing profile fields must yield Possibly Eligible, never Eligible."""
    css = _get_scheme("NSP-CSS-001")
    partial_student = {
        "state": "Karnataka",
        "education_level": "Undergraduate (UG)",
        # Missing academic_percentage and annual_family_income_inr
    }
    res = evaluate_eligibility(partial_student, css)
    assert res.status == POSSIBLE_LABEL
    assert len(res.missing_information) >= 2


def test_eligible_student_matches_all_criteria() -> None:
    """Student meeting income, education, gender, and course should be Eligible."""
    pragati = _get_scheme("AICTE-PRAGATI-002")
    student = {
        "state": "Tamil Nadu",
        "domicile_state": "Tamil Nadu",
        "gender": "Female",
        "education_level": "Undergraduate (UG)",
        "course_or_degree": "B.Tech Electronics",
        "annual_family_income_inr": 600_000,
    }
    res = evaluate_eligibility(student, pragati)
    assert res.status == ELIGIBLE_LABEL
    assert res.failed_criteria == []
    assert res.missing_information == []


def test_not_eligible_when_income_or_state_fails() -> None:
    """Exceeding income limit or wrong domicile state must return Not Eligible."""
    svmcm = _get_scheme("WB-SVMCM-010")
    student = {
        "state": "Maharashtra",
        "domicile_state": "Maharashtra",
        "education_level": "Undergraduate (UG)",
        "academic_percentage": 85.0,
        "annual_family_income_inr": 150_000,
    }
    res = evaluate_eligibility(student, svmcm)
    assert res.status == NOT_ELIGIBLE_LABEL
    assert any("West Bengal" in f for f in res.failed_criteria)


def test_pandas_filter_scholarships() -> None:
    """Verify multi-attribute Pandas filtering returns expected schemes."""
    wb_ug = filter_scholarships(
        VERIFIED_SCHOLARSHIPS,
        state="West Bengal",
        education_level="Undergraduate (UG)",
        scholarship_type="State",
    )
    assert [s["id"] for s in wb_ug] == ["WB-SVMCM-010"]

    aicte_only = filter_scholarships(
        VERIFIED_SCHOLARSHIPS,
        scholarship_type="AICTE",
    )
    assert {s["id"] for s in aicte_only} == {"AICTE-PRAGATI-002", "AICTE-SAKSHAM-003"}
