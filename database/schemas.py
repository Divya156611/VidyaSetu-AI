"""
Pydantic validation schemas for VidyaSetu AI.

Validates user inputs before saving to SQLite/PostgreSQL and enforces privacy
guardrails (no Aadhaar, passwords, or bank details; explicit consent required).
"""

from __future__ import annotations

import re
from typing import Optional

from pydantic import BaseModel, Field, field_validator


FORBIDDEN_SENSITIVE_PATTERN = re.compile(
    r"\b(aadhaar|aadhar|uidai|ifsc|account\s*number|password|pin\s*code\s*bank|cvv)\b",
    re.IGNORECASE,
)


class StudentProfileInput(BaseModel):
    """Validated student profile payload collected by Page 2."""

    profile_key: str = Field(default="default_student", min_length=1, max_length=64)

    # Personal
    full_name: Optional[str] = Field(default=None, max_length=120)
    state: str = Field(..., min_length=2, max_length=80)
    district: Optional[str] = Field(default=None, max_length=100)
    age: Optional[int] = Field(default=None, ge=5, le=65)
    date_of_birth: Optional[str] = Field(default=None, max_length=20)
    gender: Optional[str] = Field(default=None, max_length=40)

    # Education
    education_level: str = Field(..., min_length=2, max_length=80)
    course_or_degree: Optional[str] = Field(default=None, max_length=120)
    current_year_of_study: Optional[str] = Field(default=None, max_length=40)
    institution_type: Optional[str] = Field(default=None, max_length=80)
    academic_score_type: Optional[str] = Field(default="Percentage", max_length=20)
    academic_percentage: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    previous_qualification: Optional[str] = Field(default=None, max_length=120)

    # Eligibility-related
    annual_family_income_inr: Optional[int] = Field(default=None, ge=0, le=100_000_000)
    income_range_label: Optional[str] = Field(default=None, max_length=80)
    category: Optional[str] = Field(default=None, max_length=40)
    disability_status: Optional[str] = Field(default=None, max_length=40)
    domicile_state: Optional[str] = Field(default=None, max_length=80)
    minority_community: Optional[str] = Field(default=None, max_length=60)
    is_single_girl_child: bool = False
    is_first_generation_learner: bool = False

    # Explicit informed consent
    consent_given: bool = False

    @field_validator("full_name", "district", "course_or_degree", "previous_qualification")
    @classmethod
    def sanitize_optional_strings(cls, value: Optional[str]) -> Optional[str]:
        """Strip whitespace and block accidental entry of forbidden sensitive data."""
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            return None
        if FORBIDDEN_SENSITIVE_PATTERN.search(cleaned):
            raise ValueError("Do not enter Aadhaar numbers, passwords, or bank details.")
        return cleaned

    @field_validator("consent_given")
    @classmethod
    def require_consent(cls, value: bool) -> bool:
        """Ensure student has explicitly consented before saving profile data."""
        if not value:
            raise ValueError(
                "Please review the privacy notice and confirm consent before saving your profile."
            )
        return value
