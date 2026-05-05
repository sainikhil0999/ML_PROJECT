import streamlit as st


def render_sidebar():
    st.sidebar.markdown(
        """
        <div class="brand-block">
            <div class="brand-title">DermaSense</div>
            <div class="brand-subtitle">AI PLATFORM</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page = st.sidebar.radio(
        "Navigation",
        ["Overview", "Analytics", "Risk Prediction", "Ingredient Assistant"],
        index=0,
        label_visibility="collapsed",
    )

    st.sidebar.markdown("---")
    st.sidebar.caption("Current release focuses on Overview and Analytics.")

    return page