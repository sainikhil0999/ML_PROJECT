import streamlit as st


def render_page_header(title: str, description: str):
    st.markdown(
        f"""
        <div class="page-hero">
            <h1 style="margin:0; color:#0f172a;">{title}</h1>
            <p style="margin:8px 0 0 0; color:#475569; font-size:1rem;">
                {description}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )