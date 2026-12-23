"""
Phase 1 smoke tests for VidyaSetu AI.

Verifies that configuration, official portal metadata, zero-fabrication defaults,
and UI modules import cleanly without errors.
"""

from __future__ import annotations

from pathlib import Path
from streamlit.testing.v1 import AppTest

from config.settings import (
    APP_HERO_HEADING,
    APP_NAME,
    OFFICIAL_PORTALS,
    PAGES,
    PHASE_1_SCHOLARSHIP_PREVIEWS,
)


def test_app_metadata() -> None:
    """Verify required application headings and page definitions."""
    assert APP_NAME == "VidyaSetu AI"
    assert APP_HERO_HEADING == "Your Education Deserves Every Opportunity."
    page_ids = [page["id"] for page in PAGES]
    assert page_ids == [
        "home",
        "profile",
        "discover",
        "details",
        "assistant",
        "tracker",
    ]


def test_official_portals_use_https() -> None:
    """Verify all official portal references point to real HTTPS government/statutory domains."""
    assert len(OFFICIAL_PORTALS) >= 3
    for portal in OFFICIAL_PORTALS:
        assert portal["url"].startswith("https://")
        assert portal["name"]


def test_scholarship_previews_mark_verification_required() -> None:
    """Ensure Phase 1 previews never invent unverified deadlines or amounts."""
    assert len(PHASE_1_SCHOLARSHIP_PREVIEWS) >= 1
    for item in PHASE_1_SCHOLARSHIP_PREVIEWS:
        assert item["id"]
        assert item["official_url"].startswith("https://")
        assert item["source_url"].startswith("https://")
        assert "Verification required" in item["deadline"]
        assert "Verification required" in item["benefit"]
        assert item["status"] == "Verification required"


def test_streamlit_home_renders_and_navigates() -> None:
    """Render app.py via Streamlit AppTest and verify primary CTA navigation."""
    app_path = Path(__file__).resolve().parent.parent / "app.py"
    at = AppTest.from_file(str(app_path))
    at.run(timeout=15)

    assert not at.exception
    assert at.session_state["current_page"] == "home"

    # Verify the main CTA button exists and navigates to Find Scholarships
    find_buttons = [btn for btn in at.button if "Find My Scholarships" in btn.label]
    assert len(find_buttons) == 1
    find_buttons[0].click().run(timeout=15)

    assert not at.exception
    assert at.session_state["current_page"] == "discover"
