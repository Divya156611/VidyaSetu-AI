"""
Application settings, paths, and verified portal metadata for VidyaSetu AI.

All configuration values are centralized here so UI, database, RAG, and agent
modules stay cleanly separated and easy to maintain.
"""

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

# Base project directory (VidyaSetu AI/)
BASE_DIR: Path = Path(__file__).resolve().parent.parent

# Load environment variables from .env if present (never hardcode secrets)
load_dotenv(BASE_DIR / ".env")

# Directory paths for data, database, and vector store
DATA_DIR: Path = BASE_DIR / "data"
DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'vidyasetu.db'}")
CHROMA_PERSIST_DIR: Path = Path(
    os.getenv("CHROMA_PERSIST_DIR", str(DATA_DIR / "chroma_db"))
)

# API Configuration (dynamic getters allow live .env reloads without restart issues)
def get_gemini_api_key() -> str:
    """Load .env if unset in process env and return GEMINI_API_KEY."""
    load_dotenv(BASE_DIR / ".env", override=False)
    return os.getenv("GEMINI_API_KEY", "").strip()


def get_gemini_model() -> str:
    """Return configured Gemini chat model name."""
    return os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash"


def get_gemini_embedding_model() -> str:
    """Return configured Gemini embedding model name."""
    return (
        os.getenv("GEMINI_EMBEDDING_MODEL", "models/text-embedding-004").strip()
        or "models/text-embedding-004"
    )


GEMINI_API_KEY: str = get_gemini_api_key()
GEMINI_MODEL: str = get_gemini_model()
GEMINI_EMBEDDING_MODEL: str = get_gemini_embedding_model()

# Application Metadata
APP_NAME: str = "VidyaSetu AI"
APP_TAGLINE: str = "AI-Powered Scholarship Discovery & Eligibility Assistant for Indian Students"
APP_HERO_HEADING: str = "Your Education Deserves Every Opportunity."
APP_VERSION: str = "1.0.0"
APP_ENV: str = os.getenv("APP_ENV", "development")

# Navigation Pages (all 6 planned pages; Phases 2-7 unlock progressively)
PAGES: list[dict[str, str]] = [
    {"id": "home", "label": "Home Dashboard", "icon": "🏠", "phase": "Phase 1"},
    {"id": "profile", "label": "Student Profile", "icon": "🎓", "phase": "Phase 2"},
    {"id": "discover", "label": "Find Scholarships", "icon": "🔍", "phase": "Phase 3"},
    {"id": "details", "label": "Scholarship Details", "icon": "📄", "phase": "Phase 3"},
    {"id": "assistant", "label": "AI Eligibility Assistant", "icon": "✨", "phase": "Phase 5"},
    {"id": "tracker", "label": "Application Tracker", "icon": "📌", "phase": "Phase 7"},
]

# Official Indian Government & Statutory Scholarship Portals
# Note: These portals do not expose public APIs; scheme details must be
# manually verified from official notifications or ingested PDFs.
OFFICIAL_PORTALS: list[dict[str, str]] = [
    {
        "name": "National Scholarship Portal (NSP)",
        "authority": "Government of India",
        "url": "https://scholarships.gov.in/",
        "summary": "Central portal for Central Sector, UGC, AICTE, and State scholarship schemes.",
    },
    {
        "name": "Ministry of Education",
        "authority": "Government of India",
        "url": "https://www.education.gov.in/",
        "summary": "Official notifications, scheme guidelines, and national higher education initiatives.",
    },
    {
        "name": "University Grants Commission (UGC)",
        "authority": "Statutory Body, MoE",
        "url": "https://www.ugc.gov.in/",
        "summary": "Postgraduate, single girl child, and research fellowship schemes.",
    },
]

# Phase 1 Reference Preview Cards
# IMPORTANT: Following VidyaSetu AI's zero-fabrication policy, cycle-specific
# deadlines and amounts that require live portal verification are explicitly
# marked as "Verification required" until verified documents are ingested in Phases 3 & 6.
PHASE_1_SCHOLARSHIP_PREVIEWS: list[dict[str, str]] = [
    {
        "id": "NSP-CSS-001",
        "name": "Central Sector Scheme of Scholarship for College and University Students",
        "provider": "Department of Higher Education, Ministry of Education",
        "level": "Undergraduate / Postgraduate",
        "benefit": "Verification required (refer to official MoE / NSP guidelines)",
        "deadline": "Verification required — check NSP portal",
        "official_url": "https://scholarships.gov.in/",
        "source_url": "https://www.education.gov.in/",
        "last_verified": "Portal reference only (Phase 1)",
        "status": "Verification required",
    },
    {
        "id": "AICTE-PRAGATI-002",
        "name": "AICTE Pragati Scholarship Scheme for Girl Students",
        "provider": "All India Council for Technical Education (AICTE)",
        "level": "Technical Diploma / Degree",
        "benefit": "Verification required (refer to official AICTE / NSP notification)",
        "deadline": "Verification required — check NSP portal",
        "official_url": "https://scholarships.gov.in/",
        "source_url": "https://www.aicte-india.org/",
        "last_verified": "Portal reference only (Phase 1)",
        "status": "Verification required",
    },
    {
        "id": "UGC-ISHAN-003",
        "name": "Ishan Uday Special Scholarship Scheme for North Eastern Region",
        "provider": "University Grants Commission (UGC)",
        "level": "Undergraduate",
        "benefit": "Verification required (refer to official UGC / NSP guidelines)",
        "deadline": "Verification required — check NSP portal",
        "official_url": "https://scholarships.gov.in/",
        "source_url": "https://www.ugc.gov.in/",
        "last_verified": "Portal reference only (Phase 1)",
        "status": "Verification required",
    },
]

# Official Portal Announcements (transparent, non-fabricated guidance)
IMPORTANT_ANNOUNCEMENTS: list[dict[str, str]] = [
    {
        "title": "Verify Current Academic Cycle Dates on National Scholarship Portal",
        "tag": "Official Portal",
        "description": (
            "Opening and closing dates vary by scheme and state. Always confirm active "
            "application windows directly on scholarships.gov.in before applying."
        ),
        "url": "https://scholarships.gov.in/",
    },
    {
        "title": "Keep OTR (One Time Registration) & Academic Records Ready",
        "tag": "Guidance",
        "description": (
            "NSP uses One Time Registration (OTR) for central schemes. VidyaSetu AI never "
            "asks for Aadhaar numbers, passwords, or bank details."
        ),
        "url": "https://scholarships.gov.in/",
    },
    {
        "title": "State Domicile & Income Certificates",
        "tag": "Preparation",
        "description": (
            "Most central and state scholarships require valid income and domicile certificates "
            "issued by a competent state authority."
        ),
        "url": "https://www.education.gov.in/",
    },
]
