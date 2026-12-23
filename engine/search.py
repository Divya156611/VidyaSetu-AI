"""
Structured scholarship search and filtering using Pandas (Phase 3).

Keeps filtering deterministic, fast, and easy to inspect or unit-test.
"""

from __future__ import annotations

from typing import Any, Optional
import pandas as pd

from engine.eligibility import EligibilityResult, evaluate_eligibility


def scholarships_to_dataframe(scholarships: list[dict[str, Any]]) -> pd.DataFrame:
    """Convert scholarship records into a Pandas DataFrame for structured filtering."""
    if not scholarships:
        return pd.DataFrame()
    rows = []
    for sch in scholarships:
        crit = sch.get("criteria", {})
        rows.append(
            {
                "id": sch["id"],
                "name": sch["name"],
                "provider": sch["provider"],
                "scholarship_type": sch["scholarship_type"],
                "state_scope": sch["state_scope"],
                "education_levels": sch.get("education_levels", []),
                "courses": sch.get("courses", []),
                "allowed_states": crit.get("allowed_states", []),
                "allowed_categories": crit.get("allowed_categories", []),
                "max_annual_income_inr": crit.get("max_annual_income_inr"),
                "application_status": sch.get("application_status", "Verification required"),
                "searchable_text": " ".join(
                    [
                        sch["name"],
                        sch["provider"],
                        sch["description"],
                        sch["eligibility_summary"],
                        " ".join(sch.get("courses", [])),
                        sch["state_scope"],
                    ]
                ).lower(),
            }
        )
    return pd.DataFrame(rows)


def filter_scholarships(
    scholarships: list[dict[str, Any]],
    *,
    query: str = "",
    state: str = "All",
    education_level: str = "All",
    course: str = "",
    max_income_inr: Optional[int] = None,
    category: str = "All",
    scholarship_type: str = "All",
    application_status: str = "All",
    provider: str = "All",
) -> list[dict[str, Any]]:
    """Filter scholarships using Pandas and return matching scholarship dictionaries."""
    df = scholarships_to_dataframe(scholarships)
    if df.empty:
        return []

    mask = pd.Series([True] * len(df), index=df.index)

    if query.strip():
        q = query.strip().lower()
        mask &= df["searchable_text"].str.contains(q, regex=False, na=False)

    if state and state != "All":
        mask &= df["allowed_states"].apply(
            lambda states: len(states) == 0 or any(s.lower() == state.lower() for s in states)
        )

    if education_level and education_level != "All":
        mask &= df["education_levels"].apply(
            lambda levels: any(education_level.lower() == lvl.lower() for lvl in levels)
        )

    if course.strip():
        c = course.strip().lower()
        mask &= df["searchable_text"].str.contains(c, regex=False, na=False)

    if max_income_inr is not None:
        mask &= df["max_annual_income_inr"].apply(
            lambda limit: pd.isna(limit) or int(limit) >= max_income_inr
        )

    if category and category != "All":
        mask &= df["allowed_categories"].apply(
            lambda cats: len(cats) == 0 or any(cat.lower() == category.lower() for cat in cats)
        )

    if scholarship_type and scholarship_type != "All":
        mask &= df["scholarship_type"].str.lower() == scholarship_type.lower()

    if application_status and application_status != "All":
        mask &= df["application_status"].str.lower() == application_status.lower()

    if provider and provider != "All":
        mask &= df["provider"].str.lower() == provider.lower()

    matched_ids = set(df.loc[mask, "id"].tolist())
    return [sch for sch in scholarships if sch["id"] in matched_ids]


def evaluate_all_scholarships(
    student: Optional[dict[str, Any]],
    scholarships: list[dict[str, Any]],
) -> list[tuple[dict[str, Any], EligibilityResult]]:
    """Pair each scholarship with its deterministic EligibilityResult and sort by relevance."""
    rank_order = {
        "Eligible": 0,
        "Possibly Eligible — More Information Required": 1,
        "Not Eligible": 2,
    }
    paired = [(sch, evaluate_eligibility(student, sch)) for sch in scholarships]
    paired.sort(key=lambda item: (rank_order.get(item[1].status, 3), item[0]["name"]))
    return paired
