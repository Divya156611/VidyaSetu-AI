"""
Custom CSS design system for VidyaSetu AI.

Modern EdTech SaaS aesthetic inspired by Notion and Linear:
- Clean off-white canvas (#F8FAFC) with crisp #FFFFFF elevated surfaces
- Deep navy typography (#0F172A) with slate secondary text (#475569)
- Restrained indigo (#4F46E5) and violet (#7C3AED) accents
- Consistent 1px hairline borders (#E2E8F0), soft elevation, and responsive layout
"""

import streamlit as st


CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

:root {
    --bg-main: #F8FAFC;
    --bg-surface: #FFFFFF;
    --bg-subtle: #F1F5F9;
    --text-navy: #0F172A;
    --text-secondary: #475569;
    --text-muted: #64748B;
    --accent-indigo: #4F46E5;
    --accent-purple: #7C3AED;
    --border-subtle: #E2E8F0;
    --shadow-xs: 0 1px 2px rgba(15, 23, 42, 0.04);
    --shadow-soft: 0 4px 18px rgba(15, 23, 42, 0.045);
    --shadow-hover: 0 10px 26px rgba(79, 70, 229, 0.09);
}

/* Global App Canvas */
.stApp {
    background-color: var(--bg-main);
    color: var(--text-navy);
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

/* Main Content Container */
.block-container {
    padding-top: 1.75rem;
    padding-bottom: 3rem;
    max-width: 1200px;
}

/* Minimal Header Chrome */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {
    background: rgba(248, 250, 252, 0.88);
    backdrop-filter: blur(10px);
    border-bottom: 1px solid rgba(226, 232, 240, 0.6);
}

/* Typography */
h1, h2, h3, .vs-heading {
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    color: var(--text-navy);
    letter-spacing: -0.02em;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid var(--border-subtle);
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.25rem;
}

.vs-brand-box {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.35rem 0.2rem 1rem 0.2rem;
    border-bottom: 1px solid var(--border-subtle);
    margin-bottom: 1rem;
}

.vs-brand-logo {
    width: 40px;
    height: 40px;
    border-radius: 11px;
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 1.05rem;
    box-shadow: 0 4px 12px rgba(79, 70, 229, 0.24);
    flex-shrink: 0;
}

.vs-brand-title {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-weight: 700;
    font-size: 1.08rem;
    color: var(--text-navy);
    line-height: 1.2;
}

.vs-brand-subtitle {
    font-size: 0.74rem;
    color: var(--text-muted);
    margin-top: 0.1rem;
}

/* Buttons */
.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    font-size: 0.89rem;
    padding: 0.52rem 1.05rem;
    transition: all 0.16s ease;
    border: 1px solid var(--border-subtle);
    box-shadow: var(--shadow-xs);
}

.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #4F46E5 0%, #6D28D9 100%);
    color: #FFFFFF;
    border: 1px solid #4338CA;
    box-shadow: 0 4px 14px rgba(79, 70, 229, 0.22);
}

.stButton > button[kind="primary"]:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 18px rgba(79, 70, 229, 0.30);
}

.stButton > button[kind="secondary"] {
    background-color: #FFFFFF;
    color: var(--text-navy);
    border: 1px solid var(--border-subtle);
}

.stButton > button[kind="secondary"]:hover {
    border-color: #C7D2FE;
    background-color: #F8FAFC;
    color: #4338CA;
}

/* Inputs & Selectboxes */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div,
textarea {
    border-radius: 10px !important;
    border-color: var(--border-subtle) !important;
    background-color: #FFFFFF !important;
}

/* Hero Banner */
.vs-hero {
    background: linear-gradient(135deg, #EEF2FF 0%, #F5F3FF 48%, #FFFFFF 100%);
    border: 1px solid #E0E7FF;
    border-radius: 18px;
    padding: 2.1rem 2.2rem 1.9rem 2.2rem;
    box-shadow: var(--shadow-soft);
    margin-bottom: 1.25rem;
}

.vs-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background: rgba(79, 70, 229, 0.09);
    color: #4338CA;
    border: 1px solid rgba(79, 70, 229, 0.16);
    font-size: 0.77rem;
    font-weight: 600;
    padding: 0.28rem 0.75rem;
    border-radius: 999px;
    margin-bottom: 0.85rem;
}

.vs-hero-title {
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    font-size: 2.2rem;
    font-weight: 800;
    color: var(--text-navy);
    line-height: 1.16;
    margin: 0 0 0.75rem 0;
}

.vs-hero-desc {
    font-size: 1.01rem;
    color: var(--text-secondary);
    line-height: 1.62;
    max-width: 740px;
    margin: 0;
}

/* KPI Stat Cards */
.vs-kpi-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 1rem 1.15rem;
    box-shadow: var(--shadow-xs);
    height: 100%;
}

.vs-kpi-label {
    font-size: 0.76rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--text-muted);
    margin-bottom: 0.35rem;
}

.vs-kpi-value {
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    font-size: 1.55rem;
    font-weight: 800;
    color: var(--text-navy);
    line-height: 1.15;
}

.vs-kpi-sub {
    font-size: 0.79rem;
    color: var(--text-secondary);
    margin-top: 0.28rem;
}

/* Section Headers */
.vs-section-header {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.4rem;
    margin: 1.6rem 0 0.9rem 0;
    padding-bottom: 0.45rem;
    border-bottom: 1px solid #F1F5F9;
}

.vs-section-title {
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    font-size: 1.22rem;
    font-weight: 700;
    color: var(--text-navy);
    margin: 0;
}

.vs-section-sub {
    font-size: 0.85rem;
    color: var(--text-muted);
}

/* Feature Cards */
.vs-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 15px;
    padding: 1.25rem;
    box-shadow: var(--shadow-soft);
    transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
    height: 100%;
}

.vs-card:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-hover);
    border-color: #C7D2FE;
}

.vs-icon-badge {
    width: 40px;
    height: 40px;
    border-radius: 11px;
    background: linear-gradient(135deg, #EEF2FF 0%, #F3E8FF 100%);
    color: #4F46E5;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.2rem;
    margin-bottom: 0.85rem;
}

.vs-card-title {
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: var(--text-navy);
    margin: 0 0 0.35rem 0;
}

.vs-card-text {
    font-size: 0.87rem;
    color: var(--text-secondary);
    line-height: 1.5;
    margin: 0;
}

/* Scholarship Card */
.vs-sch-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 16px;
    padding: 1.3rem 1.35rem;
    box-shadow: var(--shadow-soft);
    margin-bottom: 0.65rem;
    transition: border-color 0.16s ease, box-shadow 0.16s ease;
}

.vs-sch-card:hover {
    border-color: #C7D2FE;
    box-shadow: var(--shadow-hover);
}

.vs-sch-top {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 0.75rem;
    flex-wrap: wrap;
    margin-bottom: 0.45rem;
}

.vs-sch-name {
    font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
    font-size: 1.04rem;
    font-weight: 700;
    color: var(--text-navy);
    margin: 0;
    line-height: 1.35;
}

.vs-sch-provider {
    font-size: 0.85rem;
    color: var(--text-muted);
    margin: 0.25rem 0 0.65rem 0;
}

/* Status Badges */
.vs-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    font-size: 0.74rem;
    font-weight: 600;
    padding: 0.24rem 0.65rem;
    border-radius: 999px;
    white-space: nowrap;
}

.vs-badge-eligible {
    background: #DCFCE7;
    color: #166534;
    border: 1px solid #BBF7D0;
}

.vs-badge-verify {
    background: #FEF3C7;
    color: #92400E;
    border: 1px solid #FDE68A;
}

.vs-badge-not {
    background: #FEE2E2;
    color: #991B1B;
    border: 1px solid #FECACA;
}

.vs-badge-info {
    background: #EEF2FF;
    color: #3730A3;
    border: 1px solid #C7D2FE;
}

.vs-meta-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
    gap: 0.75rem;
    padding: 0.75rem 0;
    border-top: 1px solid #F1F5F9;
    border-bottom: 1px solid #F1F5F9;
    margin-bottom: 0.7rem;
}

.vs-meta-label {
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--text-muted);
    font-weight: 600;
}

.vs-meta-value {
    font-size: 0.85rem;
    color: var(--text-navy);
    font-weight: 500;
    margin-top: 0.15rem;
    line-height: 1.4;
}

.vs-link {
    color: #4F46E5;
    font-weight: 600;
    font-size: 0.85rem;
    text-decoration: none;
}

.vs-link:hover {
    text-decoration: underline;
}

/* Announcement Item */
.vs-announce-card {
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-left: 4px solid #4F46E5;
    border-radius: 12px;
    padding: 0.95rem 1.1rem;
    box-shadow: var(--shadow-xs);
    margin-bottom: 0.75rem;
}

.vs-announce-title {
    font-weight: 700;
    font-size: 0.94rem;
    color: var(--text-navy);
    margin: 0.3rem 0 0.25rem 0;
}

.vs-announce-desc {
    font-size: 0.85rem;
    color: var(--text-secondary);
    line-height: 1.5;
    margin: 0 0 0.45rem 0;
}

/* Agent Trace Pill Strip */
.vs-trace-strip {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.4rem;
    padding: 0.45rem 0.75rem;
    background: #F8FAFC;
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    margin-bottom: 0.65rem;
    font-size: 0.78rem;
    color: var(--text-secondary);
}

.vs-trace-step {
    background: #EEF2FF;
    color: #3730A3;
    border: 1px solid #C7D2FE;
    border-radius: 999px;
    padding: 0.14rem 0.55rem;
    font-weight: 600;
}

/* Empty State */
.vs-empty-state {
    background: #FFFFFF;
    border: 1px dashed #CBD5E1;
    border-radius: 16px;
    padding: 2rem 1.5rem;
    text-align: center;
    margin-top: 0.8rem;
}

/* Sidebar Profile Pill */
.vs-sidebar-profile {
    background: #F8FAFC;
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 0.75rem 0.85rem;
    margin-bottom: 0.75rem;
}

/* Responsive Adjustments */
@media (max-width: 768px) {
    .block-container {
        padding-top: 1.1rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }
    .vs-hero {
        padding: 1.4rem 1.2rem;
    }
    .vs-hero-title {
        font-size: 1.6rem;
    }
}
</style>
"""


def inject_custom_styles() -> None:
    """Inject VidyaSetu AI's custom EdTech SaaS CSS into the Streamlit page."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
