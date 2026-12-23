"""
Unit tests for Phase 2 & 7: SQLAlchemy database models, privacy guards,
student profile CRUD, application tracker, and document checklist.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError
from sqlalchemy.orm import sessionmaker

from data.scholarships_seed import VERIFIED_SCHOLARSHIPS
from database.db import create_db_engine, get_session, init_db
from database.repository import (
    delete_student_profile,
    get_saved_scholarship_ids,
    get_student_profile,
    list_scholarships,
    list_tracked_applications,
    remove_saved_scholarship,
    save_scholarship_for_student,
    update_application_tracker,
    update_document_status,
    upsert_scholarships,
    upsert_student_profile,
)
from database.schemas import StudentProfileInput


@pytest.fixture()
def temp_session_factory(tmp_path):
    db_file = tmp_path / "test_vidyasetu.db"
    engine = create_db_engine(f"sqlite:///{db_file}")
    init_db(engine)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def test_profile_requires_consent_and_blocks_sensitive_data() -> None:
    """Ensure consent is mandatory and Aadhaar/bank strings are rejected."""
    with pytest.raises(ValidationError):
        StudentProfileInput(
            state="Maharashtra",
            education_level="Undergraduate (UG)",
            consent_given=False,
        )

    with pytest.raises(ValidationError):
        StudentProfileInput(
            full_name="Aadhaar 1234",
            state="Maharashtra",
            education_level="Undergraduate (UG)",
            consent_given=True,
        )


def test_profile_crud_and_tracker_workflow(temp_session_factory) -> None:
    """Verify student profile creation, scholarship seeding, saving, tracker, and checklist."""
    with get_session(temp_session_factory) as session:
        seeded = upsert_scholarships(session, VERIFIED_SCHOLARSHIPS)
        assert seeded == len(VERIFIED_SCHOLARSHIPS)

        payload = StudentProfileInput(
            full_name="Ananya Verma",
            state="Maharashtra",
            domicile_state="Maharashtra",
            gender="Female",
            age=19,
            education_level="Undergraduate (UG)",
            course_or_degree="B.Tech Computer Science",
            academic_percentage=85.5,
            annual_family_income_inr=250_000,
            income_range_label="₹1,00,001 – ₹2,50,000",
            category="OBC",
            disability_status="No",
            consent_given=True,
        )
        saved_profile = upsert_student_profile(session, payload)
        assert saved_profile["full_name"] == "Ananya Verma"
        assert saved_profile["consent_given"] is True

        fetched = get_student_profile(session)
        assert fetched is not None
        assert fetched["academic_percentage"] == 85.5

        all_sch = list_scholarships(session)
        assert len(all_sch) == len(VERIFIED_SCHOLARSHIPS)

        # Save scholarship to tracker -> auto-creates document checklist
        assert save_scholarship_for_student(session, "AICTE-PRAGATI-002") is True
        assert "AICTE-PRAGATI-002" in get_saved_scholarship_ids(session)

        tracked = list_tracked_applications(session)
        assert len(tracked) == 1
        assert tracked[0]["status"] == "Planned"
        assert len(tracked[0]["documents"]) >= 3

        # Cannot mark Submitted without student portal confirmation
        with pytest.raises(ValueError):
            update_application_tracker(
                session,
                scholarship_id="AICTE-PRAGATI-002",
                status="Submitted (Self-Reported on Official Portal)",
                notes="Tried without confirm",
                portal_confirmed_by_student=False,
            )

        assert update_application_tracker(
            session,
            scholarship_id="AICTE-PRAGATI-002",
            status="Submitted (Self-Reported on Official Portal)",
            notes="Submitted via NSP OTR",
            portal_confirmed_by_student=True,
        ) is True

        first_doc_id = tracked[0]["documents"][0]["id"]
        assert update_document_status(session, first_doc_id, True) is True

        updated_tracked = list_tracked_applications(session)
        assert updated_tracked[0]["documents"][0]["is_ready"] is True

        assert remove_saved_scholarship(session, "AICTE-PRAGATI-002") is True
        assert list_tracked_applications(session) == []

        assert delete_student_profile(session) is True
        assert get_student_profile(session) is None
