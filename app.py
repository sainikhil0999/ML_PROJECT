import streamlit as st

from components.sidebar import render_sidebar
from components.styles import apply_global_styles
from views.overview import render as render_overview
from views.analytics import render as render_analytics
from views.risk_prediction import render as render_risk_prediction
from views.ingredient_assistant import render as render_ingredient_assistant

st.set_page_config(
    page_title="DermaSense AI",
    page_icon="🧴",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_global_styles()

page = render_sidebar()

if page == "Overview":
    render_overview()
elif page == "Analytics":
    render_analytics()
elif page == "Risk Prediction":
    render_risk_prediction()
elif page == "Ingredient Assistant":
    render_ingredient_assistant()