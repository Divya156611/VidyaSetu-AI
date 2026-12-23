"""
Reusable UI rendering helpers for VidyaSetu AI.

All dynamic strings passed into custom HTML are escaped with `html.escape` so
no user or dataset input can break layout or introduce HTML injection.
"""

from __future__ import annotations

import html
import streamlit as st


def render_brand_header(app_name: str, version: str) -> None:
    """Render the VidyaSetu AI brand lockup at the top of the sidebar."""
    safe_name = html.escape(app_name)
    safe_version = html.escape(version)
    st.markdown(
        f"""
        <div class="vs-brand-box">
            <div class="vs-brand-logo">VS</div>
            <div>
                <div class="vs-brand-title">{safe_name}</div>
                <div class="vs-brand-subtitle">Scholarship Copilot · v{safe_version}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero_banner(badge_text: str, heading: str, description: str) -> None:
    """Render the welcome hero card on the Home Dashboard."""
    safe_badge = html.escape(badge_text)
    safe_heading = html.escape(heading)
    safe_desc = html.escape(description)
    st.markdown(
        f"""
        <div class="vs-hero">
            <div class="vs-pill">{safe_badge}</div>
            <h1 class="vs-hero-title">{safe_heading}</h1>
            <p class="vs-hero-desc">{safe_desc}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, subtitle: str = "") -> None:
    """Render a clean SaaS KPI stat tile."""
    safe_label = html.escape(label)
    safe_value = html.escape(value)
    safe_sub = html.escape(subtitle)
    sub_html = f'<div class="vs-kpi-sub">{safe_sub}</div>' if safe_sub else ""
    st.markdown(
        f"""
        <div class="vs-kpi-card">
            <div class="vs-kpi-label">{safe_label}</div>
            <div class="vs-kpi-value">{safe_value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, subtitle: str = "") -> None:
    """Render a consistent section header with an optional right-aligned subtitle."""
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle)
    sub_html = f'<span class="vs-section-sub">{safe_sub}</span>' if safe_sub else ""
    st.markdown(
        f"""
        <div class="vs-section-header">
            <h2 class="vs-section-title">{safe_title}</h2>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_feature_card(icon: str, title: str, description: str) -> None:
    """Render one of the four core capability cards on the Home Dashboard."""
    safe_icon = html.escape(icon)
    safe_title = html.escape(title)
    safe_desc = html.escape(description)
    st.markdown(
        f"""
        <div class="vs-card">
            <div class="vs-icon-badge">{safe_icon}</div>
            <div class="vs-card-title">{safe_title}</div>
            <p class="vs-card-text">{safe_desc}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_scholarship_preview_card(scholarship: dict[str, str]) -> None:
    """Render a transparent scholarship preview card with source verification status."""
    name = html.escape(scholarship["name"])
    provider = html.escape(scholarship["provider"])
    level = html.escape(scholarship["level"])
    benefit = html.escape(scholarship["benefit"])
    deadline = html.escape(scholarship["deadline"])
    status = html.escape(scholarship["status"])
    last_verified = html.escape(scholarship["last_verified"])
    official_url = html.escape(scholarship["official_url"], quote=True)
    source_url = html.escape(scholarship["source_url"], quote=True)

    st.markdown(
        f"""
        <div class="vs-sch-card">
            <div class="vs-sch-top">
                <div>
                    <div class="vs-sch-name">{name}</div>
                    <div class="vs-sch-provider">{provider}</div>
                </div>
                <span class="vs-badge vs-badge-verify">{status}</span>
            </div>
            <div class="vs-meta-grid">
                <div>
                    <div class="vs-meta-label">Education Level</div>
                    <div class="vs-meta-value">{level}</div>
                </div>
                <div>
                    <div class="vs-meta-label">Benefits</div>
                    <div class="vs-meta-value">{benefit}</div>
                </div>
                <div>
                    <div class="vs-meta-label">Application Deadline</div>
                    <div class="vs-meta-value">{deadline}</div>
                </div>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                <span style="font-size:0.78rem; color:#64748B;">Last verified: {last_verified}</span>
                <div style="display:flex; gap:1rem;">
                    <a class="vs-link" href="{source_url}" target="_blank" rel="noopener noreferrer">Official Source ↗</a>
                    <a class="vs-link" href="{official_url}" target="_blank" rel="noopener noreferrer">Apply Portal ↗</a>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_announcement_card(announcement: dict[str, str]) -> None:
    """Render an official scholarship announcement or student guidance card."""
    tag = html.escape(announcement["tag"])
    title = html.escape(announcement["title"])
    desc = html.escape(announcement["description"])
    url = html.escape(announcement["url"], quote=True)

    st.markdown(
        f"""
        <div class="vs-announce-card">
            <span class="vs-badge vs-badge-info">{tag}</span>
            <div class="vs-announce-title">{title}</div>
            <p class="vs-announce-desc">{desc}</p>
            <a class="vs-link" href="{url}" target="_blank" rel="noopener noreferrer">Visit Official Portal ↗</a>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_agent_trace_strip(agent_trace: list[str], mode_label: str) -> None:
    """Render a compact LangGraph agent handoff trace strip above AI replies."""
    if not agent_trace:
        return
    steps_html = " → ".join(
        f'<span class="vs-trace-step">{html.escape(step)}</span>' for step in agent_trace
    )
    safe_mode = html.escape(mode_label)
    st.markdown(
        f"""
        <div class="vs-trace-strip">
            <strong style="color:#0F172A;">LangGraph Flow:</strong>
            {steps_html}
            <span style="margin-left:auto; color:#64748B; font-weight:500;">{safe_mode}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_phase_state(page_title: str, phase: str, summary: str) -> None:
    """Render a clean empty state notice."""
    safe_title = html.escape(page_title)
    safe_phase = html.escape(phase)
    safe_summary = html.escape(summary)

    st.markdown(
        f"""
        <div class="vs-empty-state">
            <span class="vs-badge vs-badge-info">Scheduled for {safe_phase}</span>
            <h2 style="margin:0.8rem 0 0.5rem 0; font-size:1.35rem;">{safe_title}</h2>
            <p style="color:#475569; max-width:540px; margin:0 auto; line-height:1.6;">
                {safe_summary}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
