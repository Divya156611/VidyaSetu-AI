"""
SQLAlchemy ORM database models for VidyaSetu AI.

Designed for SQLite in local development and seamless migration to PostgreSQL
by changing DATABASE_URL in `.env` (uses standard SQL types and JSON text fields).

Tables (6 required):
1. students
2. scholarships
3. eligibility_criteria
4. student_saved_scholarships
5. application_tracker
6. student_document_checklist
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utc_now() -> datetime:
    """Return timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    """Base declarative class for all ORM models."""


class Student(Base):
    """Stores student profile information without sensitive IDs (no Aadhaar/bank/passwords)."""

    __tablename__ = "students"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    profile_key: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, default="default_student")

    # Step 1: Personal information
    full_name: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    state: Mapped[str] = mapped_column(String(80), nullable=False)
    district: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    date_of_birth: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    gender: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)

    # Step 2: Education information
    education_level: Mapped[str] = mapped_column(String(80), nullable=False)
    course_or_degree: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    current_year_of_study: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    institution_type: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    academic_score_type: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)  # Percentage or CGPA
    academic_percentage: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    previous_qualification: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)

    # Step 3: Eligibility & Consent
    annual_family_income_inr: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    income_range_label: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    disability_status: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    domicile_state: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    minority_community: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    is_single_girl_child: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_first_generation_learner: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    consent_given: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    consent_timestamp: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    # Relationships
    saved_scholarships: Mapped[list["StudentSavedScholarship"]] = relationship(
        back_populates="student", cascade="all, delete-orphan"
    )
    applications: Mapped[list["ApplicationTracker"]] = relationship(
        back_populates="student", cascade="all, delete-orphan"
    )
    document_checklist: Mapped[list["StudentDocumentChecklist"]] = relationship(
        back_populates="student", cascade="all, delete-orphan"
    )


class Scholarship(Base):
    """Master catalog of verified Indian scholarship schemes."""

    __tablename__ = "scholarships"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)  # e.g., NSP-CSS-001
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    provider: Mapped[str] = mapped_column(String(255), nullable=False)
    scholarship_type: Mapped[str] = mapped_column(String(80), nullable=False)  # Central, State, UGC, AICTE, Minority
    state_scope: Mapped[str] = mapped_column(String(100), nullable=False)  # All India or specific state
    education_levels_json: Mapped[str] = mapped_column(Text, nullable=False)  # JSON list of levels
    courses_json: Mapped[str] = mapped_column(Text, nullable=False)  # JSON list of courses/streams
    description: Mapped[str] = mapped_column(Text, nullable=False)
    eligibility_summary: Mapped[str] = mapped_column(Text, nullable=False)
    benefits: Mapped[str] = mapped_column(Text, nullable=False)
    required_documents_json: Mapped[str] = mapped_column(Text, nullable=False)  # JSON list of docs
    application_process: Mapped[str] = mapped_column(Text, nullable=False)
    application_deadline: Mapped[str] = mapped_column(String(160), nullable=False)
    application_status: Mapped[str] = mapped_column(String(80), nullable=False, default="Verification required")
    official_url: Mapped[str] = mapped_column(String(500), nullable=False)
    source_url: Mapped[str] = mapped_column(String(500), nullable=False)
    last_verified_date: Mapped[str] = mapped_column(String(40), nullable=False)
    data_origin: Mapped[str] = mapped_column(String(80), nullable=False, default="Official Portal Reference")

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    # Relationships
    criteria: Mapped[Optional["EligibilityCriteria"]] = relationship(
        back_populates="scholarship", uselist=False, cascade="all, delete-orphan"
    )
    saved_by: Mapped[list["StudentSavedScholarship"]] = relationship(
        back_populates="scholarship", cascade="all, delete-orphan"
    )
    applications: Mapped[list["ApplicationTracker"]] = relationship(
        back_populates="scholarship", cascade="all, delete-orphan"
    )
    document_items: Mapped[list["StudentDocumentChecklist"]] = relationship(
        back_populates="scholarship", cascade="all, delete-orphan"
    )


class EligibilityCriteria(Base):
    """Structured deterministic rules linked 1-to-1 with each scholarship."""

    __tablename__ = "eligibility_criteria"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    scholarship_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("scholarships.id", ondelete="CASCADE"), unique=True, nullable=False
    )

    allowed_education_levels_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    allowed_courses_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    allowed_states_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")  # empty => All India
    allowed_categories_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")  # empty => All
    allowed_genders_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")  # empty => All

    min_percentage: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    max_annual_income_inr: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    requires_disability: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    requires_single_girl_child: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    required_minority_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    min_age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    max_age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    required_profile_fields_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    scholarship: Mapped["Scholarship"] = relationship(back_populates="criteria")


class StudentSavedScholarship(Base):
    """Bookmarks / saved scholarships for a student."""

    __tablename__ = "student_saved_scholarships"
    __table_args__ = (UniqueConstraint("student_id", "scholarship_id", name="uq_saved_student_scholarship"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    scholarship_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("scholarships.id", ondelete="CASCADE"), nullable=False
    )
    saved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    student: Mapped["Student"] = relationship(back_populates="saved_scholarships")
    scholarship: Mapped["Scholarship"] = relationship(back_populates="saved_by")


class ApplicationTracker(Base):
    """Tracks student application workflow state (Saved / Planned / In Progress / Submitted by Student)."""

    __tablename__ = "application_tracker"
    __table_args__ = (UniqueConstraint("student_id", "scholarship_id", name="uq_tracker_student_scholarship"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    scholarship_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("scholarships.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="Planned")
    target_deadline: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    portal_confirmed_by_student: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    student: Mapped["Student"] = relationship(back_populates="applications")
    scholarship: Mapped["Scholarship"] = relationship(back_populates="applications")


class StudentDocumentChecklist(Base):
    """Tracks individual required documents per student and scholarship."""

    __tablename__ = "student_document_checklist"
    __table_args__ = (
        UniqueConstraint(
            "student_id", "scholarship_id", "document_name", name="uq_doc_student_scholarship_name"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    scholarship_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("scholarships.id", ondelete="CASCADE"), nullable=False
    )
    document_name: Mapped[str] = mapped_column(String(200), nullable=False)
    purpose: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_ready: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    student: Mapped["Student"] = relationship(back_populates="document_checklist")
    scholarship: Mapped["Scholarship"] = relationship(back_populates="document_items")
