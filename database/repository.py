"""
Database repository layer for VidyaSetu AI.

Keeps all SQLAlchemy queries cleanly separated from Streamlit UI pages.
Uses parameterized ORM queries (no raw string-concatenated SQL).
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from database.models import (
    ApplicationTracker,
    EligibilityCriteria,
    Scholarship,
    Student,
    StudentDocumentChecklist,
    StudentSavedScholarship,
)
from database.schemas import StudentProfileInput


# ---------------------------------------------------------------------------
# Document purpose explanations (used when auto-creating checklist items)
# ---------------------------------------------------------------------------
DOCUMENT_PURPOSES: dict[str, str] = {
    "Income Certificate": "Verifies annual family income against the scheme's income ceiling.",
    "Domicile / Residence Certificate": "Confirms your state of residence for state or regional schemes.",
    "Caste / Category Certificate": "Verifies SC/ST/OBC/EWS category eligibility where applicable.",
    "Minority Community Certificate / Self-Declaration": "Confirms minority community status for Ministry of Minority Affairs schemes.",
    "Disability Certificate (UDID / Medical Board)": "Confirms benchmark disability (>=40%) for Divyangjan schemes.",
    "Previous Qualifying Exam Mark Sheet": "Verifies academic percentage or merit cutoff criteria.",
    "Class 12 Mark Sheet": "Verifies board marks and percentile for UG merit scholarships.",
    "Class 10 Mark Sheet": "Verifies date of birth and secondary school qualification.",
    "Class 8 Mark Sheet / NMMSS Admit Card": "Verifies school-level academic eligibility.",
    "Bonafide Student Certificate / Institution Verification": "Confirms current enrollment at an eligible school or college.",
    "Fee Receipt / Admission Proof": "Documents current course enrollment and tuition expenses.",
    "Student Bank Passbook (for official portal only)": "Required on official government portals for DBT—never enter bank numbers into VidyaSetu AI.",
    "Single Girl Child Affidavit": "Confirms single girl child status as required by UGC schemes.",
    "Passport-size Photograph": "Standard identity photograph required during portal registration.",
}


def _safe_json_loads(raw: Optional[str], default: Any) -> Any:
    """Safely decode JSON text stored in database columns."""
    if not raw:
        return default
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return default


# ---------------------------------------------------------------------------
# Student Profile Operations (Phase 2)
# ---------------------------------------------------------------------------
def student_to_dict(student: Student) -> dict[str, Any]:
    """Convert a Student ORM instance into a clean Python dictionary."""
    return {
        "id": student.id,
        "profile_key": student.profile_key,
        "full_name": student.full_name,
        "state": student.state,
        "district": student.district,
        "age": student.age,
        "date_of_birth": student.date_of_birth,
        "gender": student.gender,
        "education_level": student.education_level,
        "course_or_degree": student.course_or_degree,
        "current_year_of_study": student.current_year_of_study,
        "institution_type": student.institution_type,
        "academic_score_type": student.academic_score_type,
        "academic_percentage": student.academic_percentage,
        "previous_qualification": student.previous_qualification,
        "annual_family_income_inr": student.annual_family_income_inr,
        "income_range_label": student.income_range_label,
        "category": student.category,
        "disability_status": student.disability_status,
        "domicile_state": student.domicile_state,
        "minority_community": student.minority_community,
        "is_single_girl_child": student.is_single_girl_child,
        "is_first_generation_learner": student.is_first_generation_learner,
        "consent_given": student.consent_given,
        "consent_timestamp": student.consent_timestamp.isoformat() if student.consent_timestamp else None,
        "updated_at": student.updated_at.isoformat() if student.updated_at else None,
    }


def upsert_student_profile(
    session: Session, payload: StudentProfileInput
) -> dict[str, Any]:
    """Create or update a student profile after Pydantic validation."""
    stmt = select(Student).where(Student.profile_key == payload.profile_key)
    existing = session.execute(stmt).scalar_one_or_none()

    now = datetime.now(timezone.utc)
    if existing is None:
        existing = Student(profile_key=payload.profile_key)
        session.add(existing)

    existing.full_name = payload.full_name
    existing.state = payload.state
    existing.district = payload.district
    existing.age = payload.age
    existing.date_of_birth = payload.date_of_birth
    existing.gender = payload.gender
    existing.education_level = payload.education_level
    existing.course_or_degree = payload.course_or_degree
    existing.current_year_of_study = payload.current_year_of_study
    existing.institution_type = payload.institution_type
    existing.academic_score_type = payload.academic_score_type
    existing.academic_percentage = payload.academic_percentage
    existing.previous_qualification = payload.previous_qualification
    existing.annual_family_income_inr = payload.annual_family_income_inr
    existing.income_range_label = payload.income_range_label
    existing.category = payload.category
    existing.disability_status = payload.disability_status
    existing.domicile_state = payload.domicile_state or payload.state
    existing.minority_community = payload.minority_community
    existing.is_single_girl_child = payload.is_single_girl_child
    existing.is_first_generation_learner = payload.is_first_generation_learner
    existing.consent_given = payload.consent_given
    if payload.consent_given and existing.consent_timestamp is None:
        existing.consent_timestamp = now

    session.flush()
    return student_to_dict(existing)


def get_student_profile(
    session: Session, profile_key: str = "default_student"
) -> Optional[dict[str, Any]]:
    """Fetch a student profile by profile_key, or None if not created yet."""
    stmt = select(Student).where(Student.profile_key == profile_key)
    student = session.execute(stmt).scalar_one_or_none()
    return student_to_dict(student) if student else None


def delete_student_profile(session: Session, profile_key: str = "default_student") -> bool:
    """Delete a student profile and all associated tracker/saved/checklist data."""
    stmt = select(Student).where(Student.profile_key == profile_key)
    student = session.execute(stmt).scalar_one_or_none()
    if student is None:
        return False
    session.delete(student)
    session.flush()
    return True


# ---------------------------------------------------------------------------
# Scholarship Catalog Operations (Phase 3)
# ---------------------------------------------------------------------------
def scholarship_to_dict(scholarship: Scholarship) -> dict[str, Any]:
    """Convert a Scholarship ORM model + criteria into a structured dict."""
    crit = scholarship.criteria
    return {
        "id": scholarship.id,
        "name": scholarship.name,
        "provider": scholarship.provider,
        "scholarship_type": scholarship.scholarship_type,
        "state_scope": scholarship.state_scope,
        "education_levels": _safe_json_loads(scholarship.education_levels_json, []),
        "courses": _safe_json_loads(scholarship.courses_json, []),
        "description": scholarship.description,
        "eligibility_summary": scholarship.eligibility_summary,
        "benefits": scholarship.benefits,
        "required_documents": _safe_json_loads(scholarship.required_documents_json, []),
        "application_process": scholarship.application_process,
        "application_deadline": scholarship.application_deadline,
        "application_status": scholarship.application_status,
        "official_url": scholarship.official_url,
        "source_url": scholarship.source_url,
        "last_verified_date": scholarship.last_verified_date,
        "data_origin": scholarship.data_origin,
        "criteria": {
            "allowed_education_levels": _safe_json_loads(crit.allowed_education_levels_json, []) if crit else [],
            "allowed_courses": _safe_json_loads(crit.allowed_courses_json, []) if crit else [],
            "allowed_states": _safe_json_loads(crit.allowed_states_json, []) if crit else [],
            "allowed_categories": _safe_json_loads(crit.allowed_categories_json, []) if crit else [],
            "allowed_genders": _safe_json_loads(crit.allowed_genders_json, []) if crit else [],
            "min_percentage": crit.min_percentage if crit else None,
            "max_annual_income_inr": crit.max_annual_income_inr if crit else None,
            "requires_disability": crit.requires_disability if crit else False,
            "requires_single_girl_child": crit.requires_single_girl_child if crit else False,
            "required_minority": _safe_json_loads(crit.required_minority_json, []) if crit else [],
            "min_age": crit.min_age if crit else None,
            "max_age": crit.max_age if crit else None,
            "required_profile_fields": _safe_json_loads(crit.required_profile_fields_json, []) if crit else [],
            "notes": crit.notes if crit else None,
        },
    }


def upsert_scholarships(session: Session, records: list[dict[str, Any]]) -> int:
    """Seed or update verified scholarship records and their eligibility criteria."""
    count = 0
    for rec in records:
        existing = session.get(Scholarship, rec["id"])
        if existing is None:
            existing = Scholarship(id=rec["id"])
            session.add(existing)

        existing.name = rec["name"]
        existing.provider = rec["provider"]
        existing.scholarship_type = rec["scholarship_type"]
        existing.state_scope = rec["state_scope"]
        existing.education_levels_json = json.dumps(rec.get("education_levels", []))
        existing.courses_json = json.dumps(rec.get("courses", []))
        existing.description = rec["description"]
        existing.eligibility_summary = rec["eligibility_summary"]
        existing.benefits = rec["benefits"]
        existing.required_documents_json = json.dumps(rec.get("required_documents", []))
        existing.application_process = rec["application_process"]
        existing.application_deadline = rec["application_deadline"]
        existing.application_status = rec.get("application_status", "Verification required")
        existing.official_url = rec["official_url"]
        existing.source_url = rec["source_url"]
        existing.last_verified_date = rec["last_verified_date"]
        existing.data_origin = rec.get("data_origin", "Official Portal Reference")

        crit_data = rec.get("criteria", {})
        if existing.criteria is None:
            existing.criteria = EligibilityCriteria(scholarship_id=rec["id"])
        crit = existing.criteria
        crit.allowed_education_levels_json = json.dumps(crit_data.get("allowed_education_levels", []))
        crit.allowed_courses_json = json.dumps(crit_data.get("allowed_courses", []))
        crit.allowed_states_json = json.dumps(crit_data.get("allowed_states", []))
        crit.allowed_categories_json = json.dumps(crit_data.get("allowed_categories", []))
        crit.allowed_genders_json = json.dumps(crit_data.get("allowed_genders", []))
        crit.min_percentage = crit_data.get("min_percentage")
        crit.max_annual_income_inr = crit_data.get("max_annual_income_inr")
        crit.requires_disability = bool(crit_data.get("requires_disability", False))
        crit.requires_single_girl_child = bool(crit_data.get("requires_single_girl_child", False))
        crit.required_minority_json = json.dumps(crit_data.get("required_minority", []))
        crit.min_age = crit_data.get("min_age")
        crit.max_age = crit_data.get("max_age")
        crit.required_profile_fields_json = json.dumps(crit_data.get("required_profile_fields", []))
        crit.notes = crit_data.get("notes")
        count += 1

    session.flush()
    return count


def list_scholarships(session: Session) -> list[dict[str, Any]]:
    """Return all scholarships ordered by name, eagerly loading criteria."""
    stmt = select(Scholarship).options(joinedload(Scholarship.criteria)).order_by(Scholarship.name)
    rows = session.execute(stmt).scalars().all()
    return [scholarship_to_dict(row) for row in rows]


def get_scholarship_by_id(session: Session, scholarship_id: str) -> Optional[dict[str, Any]]:
    """Fetch a single scholarship by ID."""
    stmt = (
        select(Scholarship)
        .options(joinedload(Scholarship.criteria))
        .where(Scholarship.id == scholarship_id)
    )
    row = session.execute(stmt).scalar_one_or_none()
    return scholarship_to_dict(row) if row else None


# ---------------------------------------------------------------------------
# Saved Scholarships, Application Tracker & Document Checklist (Phase 7)
# ---------------------------------------------------------------------------
def _get_or_create_student_id(session: Session, profile_key: str = "default_student") -> Optional[int]:
    stmt = select(Student.id).where(Student.profile_key == profile_key)
    return session.execute(stmt).scalar_one_or_none()


def save_scholarship_for_student(
    session: Session, scholarship_id: str, profile_key: str = "default_student"
) -> bool:
    """Bookmark a scholarship and initialize tracker + document checklist if student exists."""
    student_id = _get_or_create_student_id(session, profile_key)
    if student_id is None:
        return False

    existing_saved = session.execute(
        select(StudentSavedScholarship).where(
            StudentSavedScholarship.student_id == student_id,
            StudentSavedScholarship.scholarship_id == scholarship_id,
        )
    ).scalar_one_or_none()
    if existing_saved is None:
        session.add(StudentSavedScholarship(student_id=student_id, scholarship_id=scholarship_id))

    existing_tracker = session.execute(
        select(ApplicationTracker).where(
            ApplicationTracker.student_id == student_id,
            ApplicationTracker.scholarship_id == scholarship_id,
        )
    ).scalar_one_or_none()
    scholarship = session.get(Scholarship, scholarship_id)
    if existing_tracker is None and scholarship is not None:
        session.add(
            ApplicationTracker(
                student_id=student_id,
                scholarship_id=scholarship_id,
                status="Planned",
                target_deadline=scholarship.application_deadline,
                notes="",
                portal_confirmed_by_student=False,
            )
        )

    if scholarship is not None:
        sync_document_checklist_for_scholarship(session, student_id, scholarship)

    session.flush()
    return True


def remove_saved_scholarship(
    session: Session, scholarship_id: str, profile_key: str = "default_student"
) -> bool:
    """Remove a scholarship from saved bookmarks and tracker."""
    student_id = _get_or_create_student_id(session, profile_key)
    if student_id is None:
        return False

    saved = session.execute(
        select(StudentSavedScholarship).where(
            StudentSavedScholarship.student_id == student_id,
            StudentSavedScholarship.scholarship_id == scholarship_id,
        )
    ).scalar_one_or_none()
    if saved:
        session.delete(saved)

    tracker = session.execute(
        select(ApplicationTracker).where(
            ApplicationTracker.student_id == student_id,
            ApplicationTracker.scholarship_id == scholarship_id,
        )
    ).scalar_one_or_none()
    if tracker:
        session.delete(tracker)

    docs = session.execute(
        select(StudentDocumentChecklist).where(
            StudentDocumentChecklist.student_id == student_id,
            StudentDocumentChecklist.scholarship_id == scholarship_id,
        )
    ).scalars().all()
    for doc in docs:
        session.delete(doc)

    session.flush()
    return True


def get_saved_scholarship_ids(
    session: Session, profile_key: str = "default_student"
) -> set[str]:
    """Return IDs of scholarships saved by the student."""
    student_id = _get_or_create_student_id(session, profile_key)
    if student_id is None:
        return set()
    rows = session.execute(
        select(StudentSavedScholarship.scholarship_id).where(
            StudentSavedScholarship.student_id == student_id
        )
    ).scalars().all()
    return set(rows)


def sync_document_checklist_for_scholarship(
    session: Session, student_id: int, scholarship: Scholarship
) -> None:
    """Ensure checklist rows exist for all required documents of a scholarship."""
    docs = _safe_json_loads(scholarship.required_documents_json, [])
    existing_names = set(
        session.execute(
            select(StudentDocumentChecklist.document_name).where(
                StudentDocumentChecklist.student_id == student_id,
                StudentDocumentChecklist.scholarship_id == scholarship.id,
            )
        ).scalars().all()
    )
    for doc_name in docs:
        if doc_name not in existing_names:
            purpose = DOCUMENT_PURPOSES.get(
                doc_name,
                "Required by the scholarship provider to verify applicant details on the official portal.",
            )
            session.add(
                StudentDocumentChecklist(
                    student_id=student_id,
                    scholarship_id=scholarship.id,
                    document_name=doc_name,
                    purpose=purpose,
                    is_ready=False,
                )
            )


def list_tracked_applications(
    session: Session, profile_key: str = "default_student"
) -> list[dict[str, Any]]:
    """Return all tracked applications joined with scholarship details and checklists."""
    student_id = _get_or_create_student_id(session, profile_key)
    if student_id is None:
        return []

    trackers = session.execute(
        select(ApplicationTracker)
        .options(joinedload(ApplicationTracker.scholarship))
        .where(ApplicationTracker.student_id == student_id)
        .order_by(ApplicationTracker.updated_at.desc())
    ).scalars().all()

    results: list[dict[str, Any]] = []
    for tr in trackers:
        docs = session.execute(
            select(StudentDocumentChecklist)
            .where(
                StudentDocumentChecklist.student_id == student_id,
                StudentDocumentChecklist.scholarship_id == tr.scholarship_id,
            )
            .order_by(StudentDocumentChecklist.id)
        ).scalars().all()

        results.append(
            {
                "tracker_id": tr.id,
                "scholarship_id": tr.scholarship_id,
                "scholarship_name": tr.scholarship.name,
                "provider": tr.scholarship.provider,
                "official_url": tr.scholarship.official_url,
                "status": tr.status,
                "target_deadline": tr.target_deadline or tr.scholarship.application_deadline,
                "notes": tr.notes or "",
                "portal_confirmed_by_student": tr.portal_confirmed_by_student,
                "updated_at": tr.updated_at.isoformat() if tr.updated_at else "",
                "documents": [
                    {
                        "id": d.id,
                        "document_name": d.document_name,
                        "purpose": d.purpose or "",
                        "is_ready": d.is_ready,
                    }
                    for d in docs
                ],
            }
        )
    return results


ALLOWED_TRACKER_STATUSES = ("Planned", "In Progress", "Submitted (Self-Reported on Official Portal)")


def update_application_tracker(
    session: Session,
    scholarship_id: str,
    status: str,
    notes: str,
    portal_confirmed_by_student: bool,
    profile_key: str = "default_student",
) -> bool:
    """Update status and notes for a tracked scholarship application."""
    if status not in ALLOWED_TRACKER_STATUSES:
        raise ValueError(f"Unsupported tracker status: {status}")
    if status.startswith("Submitted") and not portal_confirmed_by_student:
        raise ValueError(
            "Please confirm that you personally submitted the application on the official portal."
        )

    student_id = _get_or_create_student_id(session, profile_key)
    if student_id is None:
        return False

    tracker = session.execute(
        select(ApplicationTracker).where(
            ApplicationTracker.student_id == student_id,
            ApplicationTracker.scholarship_id == scholarship_id,
        )
    ).scalar_one_or_none()
    if tracker is None:
        return False

    tracker.status = status
    tracker.notes = notes.strip()
    tracker.portal_confirmed_by_student = portal_confirmed_by_student
    session.flush()
    return True


def update_document_status(
    session: Session, document_id: int, is_ready: bool
) -> bool:
    """Toggle a checklist document's ready status."""
    doc = session.get(StudentDocumentChecklist, document_id)
    if doc is None:
        return False
    doc.is_ready = is_ready
    session.flush()
    return True


def get_student_document_summary(
    session: Session, scholarship_id: str, profile_key: str = "default_student"
) -> list[dict[str, Any]]:
    """Return document readiness for a given student & scholarship."""
    student_id = _get_or_create_student_id(session, profile_key)
    if student_id is None:
        return []
    docs = session.execute(
        select(StudentDocumentChecklist).where(
            StudentDocumentChecklist.student_id == student_id,
            StudentDocumentChecklist.scholarship_id == scholarship_id,
        )
    ).scalars().all()
    return [
        {
            "id": d.id,
            "document_name": d.document_name,
            "purpose": d.purpose or "",
            "is_ready": d.is_ready,
        }
        for d in docs
    ]
