import streamlit as st

from components.page_header import render_page_header


def render_coming_soon(title: str, description: str):
    render_page_header(title, description)

    c1, c2, c3 = st.columns([1, 2, 1])

    with c2:
        st.markdown(
            f"""
            <div class="coming-soon-card">
                <div class="coming-soon-badge">Coming Soon</div>
                <h2 style="margin-bottom:10px; color:#111827;">{title}</h2>
                <p style="color:#6b7280; margin-bottom:8px;">{description}</p>
                <p style="color:#94a3b8; font-size:14px;">
                    This module is part of the DermaSense AI roadmap and will be added in a future version.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )