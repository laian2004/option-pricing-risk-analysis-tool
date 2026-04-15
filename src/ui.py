"""Streamlit UI helpers."""

from __future__ import annotations

import streamlit as st


def inject_theme() -> None:
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=IBM+Plex+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: "Space Grotesk", "PingFang SC", sans-serif;
}

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(circle at 10% 10%, #f6efe0 0%, transparent 35%),
        radial-gradient(circle at 90% 18%, #dff0ff 0%, transparent 36%),
        #f8fafc;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0c4360, #0f3348);
}

[data-testid="stSidebar"] * {
    color: #ecf5ff !important;
}

.hero {
    background: linear-gradient(135deg, #0b5c87, #103756);
    color: #edf7ff;
    border-radius: 20px;
    padding: 1.15rem 1.2rem;
    margin-bottom: 1.1rem;
    box-shadow: 0 14px 28px rgba(15, 52, 84, 0.18);
}

.hero h1 {
    margin: 0 0 0.35rem 0;
    font-size: 1.65rem;
}

.hero p {
    margin: 0;
    color: #d9e9f8;
}

.pill-row {
    margin-top: 0.65rem;
}

.pill {
    display: inline-block;
    font-family: "IBM Plex Mono", monospace;
    font-size: 0.72rem;
    padding: 0.22rem 0.5rem;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.18);
    margin-right: 0.4rem;
}

[data-testid="stMetricValue"] {
    color: #114068;
}
</style>
        """,
        unsafe_allow_html=True,
    )


def render_hero(title: str, subtitle: str, pills: list[str] | None = None) -> None:
    tokens = "".join(f'<span class="pill">{item}</span>' for item in (pills or []))
    st.markdown(
        f"""
<section class="hero">
  <h1>{title}</h1>
  <p>{subtitle}</p>
  <div class="pill-row">{tokens}</div>
</section>
        """,
        unsafe_allow_html=True,
    )
