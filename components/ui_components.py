from __future__ import annotations

from html import escape
from pathlib import Path

import streamlit as st


def load_css(file_name: str) -> None:
    css_path = Path(file_name)
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def render_dashboard_header(title: str, subtitle: str, eyebrow: str = "AI-assisted analytics workspace") -> None:
    st.markdown(
        f"""
        <section class="dashboard-header">
            <div>
                <p class="eyebrow">{escape(eyebrow)}</p>
                <h1>{escape(title)}</h1>
                <p class="header-subtitle">{escape(subtitle)}</p>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_primary_insight(insight: str, notes: list[str] = None) -> None:
    notes_block = ""
    if notes:
        note_html = "".join(f"<li>{escape(note)}</li>" for note in notes)
        notes_block = f"<ul style='margin-top: 1.2rem; color: #475569; font-size: 0.95rem; line-height: 1.5;'>{note_html}</ul>"
        
    st.markdown(
        f"""
        <section style="background: linear-gradient(135deg, #f0f9ff 0%, #ffffff 100%); border: 1px solid #bfdbfe; border-left: 6px solid #3b82f6; padding: 2.2rem; border-radius: 12px; margin-bottom: 2rem; box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05);">
            <h2 style="font-size: 1.85rem; font-weight: 700; color: #0f172a; margin: 0; line-height: 1.4;">{escape(insight)}</h2>
            {notes_block}
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_secondary_insights(insights: list[str]) -> None:
    if not insights:
        return
    bullet_html = "".join(f"<li style='margin-bottom: 0.75rem; color: #1e293b;'>{escape(insight)}</li>" for insight in insights)
    st.markdown(
        f"""
        <section style="margin-top: 2rem; padding: 1.8rem; background: #ffffff; border-radius: 12px; border: 1px solid #cbd5e1; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);">
            <h3 style="font-size: 1.2rem; font-weight: 700; color: #0f172a; margin-bottom: 1.2rem; margin-top: 0;">Key Insights</h3>
            <ul style="font-size: 1.05rem; padding-left: 1.25rem; margin: 0; font-weight: 500;">
                {bullet_html}
            </ul>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_cards(kpi_data: list[dict[str, object]]) -> None:
    card_html = ['<section class="metric-grid">']

    for metric in kpi_data:
        tone = escape(str(metric.get("tone", "neutral")))
        card_html.append(
            f'<article class="metric-card metric-{tone}">'
            f'<p class="metric-label">{escape(str(metric["label"]))}</p>'
            f'<div class="metric-value">{escape(str(metric["value"]))}</div>'
            f'<p class="metric-meta">{escape(str(metric.get("meta", "")))}</p>'
            "</article>"
        )

    card_html.append("</section>")
    st.markdown("".join(card_html), unsafe_allow_html=True)
