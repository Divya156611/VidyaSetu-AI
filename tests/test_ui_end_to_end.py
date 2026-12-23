"""
End-to-end Streamlit UI smoke & interaction tests across all 6 pages of VidyaSetu AI.
"""

from __future__ import annotations

from pathlib import Path
from streamlit.testing.v1 import AppTest


def test_all_six_pages_render_and_interact_without_exceptions(monkeypatch) -> None:
    """Navigate through every sidebar page and exercise key interactive buttons."""
    monkeypatch.setenv("GEMINI_API_KEY", "")
    app_path = Path(__file__).resolve().parent.parent / "app.py"
    at = AppTest.from_file(str(app_path))
    at.run(timeout=20)
    assert not at.exception

    nav_keys = [
        ("nav_profile", "profile"),
        ("nav_discover", "discover"),
        ("nav_details", "details"),
        ("nav_assistant", "assistant"),
        ("nav_tracker", "tracker"),
        ("nav_home", "home"),
    ]

    for btn_key, expected_page in nav_keys:
        matching = [b for b in at.button if b.key == btn_key]
        assert len(matching) == 1, f"Missing sidebar button {btn_key}"
        matching[0].click().run(timeout=20)
        assert not at.exception, f"Exception on page {expected_page}: {at.exception}"
        assert at.session_state["current_page"] == expected_page

    # Test Details -> Check My Eligibility interaction
    [b for b in at.button if b.key == "nav_details"][0].click().run(timeout=20)
    check_btns = [b for b in at.button if "Check My Eligibility" in b.label]
    assert len(check_btns) == 1
    check_btns[0].click().run(timeout=20)
    assert not at.exception

    # Test AI Assistant -> Quick Question interaction
    [b for b in at.button if b.key == "nav_assistant"][0].click().run(timeout=20)
    quick_btns = [b for b in at.button if b.key == "quick_q_0"]
    assert len(quick_btns) == 1
    quick_btns[0].click().run(timeout=20)
    assert not at.exception
    assert len(at.session_state["assistant_history"]) == 2
