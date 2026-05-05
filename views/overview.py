import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import streamlit as st

from components.metric_cards import render_metric_cards
from components.page_header import render_page_header
from services.analytics_service import (
    get_overview_metrics,
    get_quick_highlights,
    get_category_distribution,
    get_rating_distribution,
    get_skin_type_breakdown,
    get_sentiment_distribution,
)
from services.data_loader import load_all_data

TEAL = "#0f766e"
TEAL_LIGHT = "#14b8a6"
CHART_COLORS = [
    "#0f766e", "#14b8a6", "#0ea5e9", "#6366f1",
    "#f59e0b", "#ef4444", "#8b5cf6", "#10b981",
]


def _chart_card(title, subtitle=""):
    sub = f'<div class="chart-card-subtitle">{subtitle}</div>' if subtitle else ""
    st.markdown(f'<div class="chart-card"><div class="chart-card-title">{title}</div>{sub}', unsafe_allow_html=True)


def _close():
    st.markdown("</div>", unsafe_allow_html=True)


def _section(label):
    st.markdown(f'<div class="section-heading">{label}</div>', unsafe_allow_html=True)


def render():
    products_df, reviews_df = load_all_data()

    render_page_header(
        "DermaSense AI",
        "Skincare analytics platform — product trends, brand intelligence, and review insights.",
    )

    # ── Metrics ───────────────────────────────────────────────────────────────
    metrics = get_overview_metrics(products_df, reviews_df)
    render_metric_cards([(k, str(v)) for k, v in metrics.items()])

    # ── Modules ───────────────────────────────────────────────────────────────
    _section("Platform Modules")
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
            <div class="module-card">
                <div class="module-badge-active">✦ Active</div>
                <div class="module-title">Analytics Dashboard</div>
                <div class="module-text">Deep-dive into product trends, brand performance,
                review patterns, and cross-table insights with interactive filters.</div>
            </div>""", unsafe_allow_html=True)

    with c2:
        st.markdown("""
            <div class="module-card">
                <div class="module-badge-soon">⏳ Coming Soon</div>
                <div class="module-title">Risk Prediction</div>
                <div class="module-text">ML-powered skin compatibility scoring,
                flagged ingredients, and product risk assessment.</div>
            </div>""", unsafe_allow_html=True)

    with c3:
        st.markdown("""
            <div class="module-card">
                <div class="module-badge-soon">⏳ Coming Soon</div>
                <div class="module-title">Ingredient Assistant</div>
                <div class="module-text">AI-powered ingredient breakdowns, product comparisons,
                and personalised skincare guidance.</div>
            </div>""", unsafe_allow_html=True)

    # ── Highlights ────────────────────────────────────────────────────────────
    _section("Quick Highlights")
    highlights = get_quick_highlights(products_df, reviews_df)
    h1, h2, h3, h4 = st.columns(4)
    for col, (key, val) in zip([h1, h2, h3, h4], highlights.items()):
        with col:
            st.markdown(f"""
                <div class="insight-card">
                    <div class="insight-title">{key}</div>
                    <div class="insight-value">{val}</div>
                </div>""", unsafe_allow_html=True)

    st.markdown("<div style='margin-top:8px'></div>", unsafe_allow_html=True)

    # ── Snapshot charts row 1 ─────────────────────────────────────────────────
    _section("Snapshot Charts")
    x1, x2, x3 = st.columns(3)

    with x1:
        _chart_card("Products by Category", "Primary category breakdown")
        df = get_category_distribution(products_df)
        if not df.empty:
            fig = px.bar(df, x="count", y="category", orientation="h",
                         color="count", color_continuous_scale=[[0, "#d1fae5"], [1, TEAL]])
            fig.update_layout(showlegend=False, coloraxis_showscale=False, height=320,
                               margin=dict(l=0, r=10, t=10, b=10))
            fig.update_traces(hovertemplate="%{y}: %{x:,}<extra></extra>")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No data")
        _close()

    with x2:
        _chart_card("Rating Distribution", "Star ratings across all reviews")
        df = get_rating_distribution(reviews_df)
        if not df.empty:
            df["rating"] = df["rating"].astype(str) + "★"
            fig = px.bar(df, x="rating", y="count", color="count",
                         color_continuous_scale=[[0, "#fde68a"], [1, "#f59e0b"]])
            fig.update_layout(showlegend=False, coloraxis_showscale=False, height=320,
                               margin=dict(l=0, r=10, t=10, b=10))
            fig.update_traces(hovertemplate="Rating %{x}: %{y:,} reviews<extra></extra>")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No data")
        _close()

    with x3:
        _chart_card("Reviewer Skin Types", "Distribution of skin type tags")
        df = get_skin_type_breakdown(reviews_df)
        if not df.empty:
            fig = px.pie(df, names="skin_type", values="count", hole=0.55,
                         color_discrete_sequence=CHART_COLORS)
            fig.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10),
                               legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5))
            fig.update_traces(textposition="inside", textinfo="percent",
                               hovertemplate="%{label}: %{value:,}<extra></extra>")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No data")
        _close()

    # ── Snapshot charts row 2 ─────────────────────────────────────────────────
    y1, y2 = st.columns([1, 2])

    with y1:
        _chart_card("Review Sentiment", "Based on keyword analysis of review text")
        sentiment_df = get_sentiment_distribution(reviews_df)
        if not sentiment_df.empty:
            sentiment_colors = {"Positive": "#10b981", "Neutral": "#94a3b8", "Negative": "#ef4444"}
            colors = [sentiment_colors.get(s, "#94a3b8") for s in sentiment_df["sentiment"]]
            fig = px.pie(sentiment_df, names="sentiment", values="count", hole=0.60,
                         color_discrete_sequence=colors)
            fig.update_layout(height=300, margin=dict(l=10, r=10, t=10, b=10),
                               legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5))
            fig.update_traces(textposition="inside", textinfo="percent",
                               hovertemplate="%{label}: %{value:,}<extra></extra>")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Sentiment not available")
        _close()

    with y2:
        _chart_card("Missing Value Overview", "% missing per key column — >90% columns are not useful")
        missing_data = {
            "sale_price_usd": 96.8, "value_price_usd": 94.7, "variation_desc": 85.3,
            "helpfulness": 51.3, "review_title": 28.4, "highlights": 26.0,
            "size": 19.2, "is_recommended": 15.3, "ingredients": 11.1, "tertiary_category": 11.7,
        }
        mv_df = pd.DataFrame(list(missing_data.items()), columns=["column", "missing_pct"])
        mv_df = mv_df.sort_values("missing_pct")
        colors = ["#ef4444" if v > 90 else "#f59e0b" if v > 40 else "#94a3b8" for v in mv_df["missing_pct"]]
        fig = go.Figure(go.Bar(
            x=mv_df["missing_pct"], y=mv_df["column"], orientation="h",
            marker_color=colors,
            text=[f"{v}%" for v in mv_df["missing_pct"]],
            textposition="outside",
            hovertemplate="%{y}: %{x}% missing<extra></extra>",
        ))
        fig.update_layout(height=300, margin=dict(l=0, r=60, t=10, b=10),
                           xaxis=dict(range=[0, 110], ticksuffix="%"))
        st.plotly_chart(fig, use_container_width=True)
        _close()

    # ── EDA findings ──────────────────────────────────────────────────────────
    _section("EDA Key Findings")
    e1, e2, e3, e4 = st.columns(4)
    findings = [
        ("📊", "Skewness", "price_usd, reviews & loves_count are right-skewed. Use median for imputation."),
        ("📦", "Outliers", "Extreme values in price ($1,900), reviews (21,281) and loves (1.4M). Mean is unreliable."),
        ("🔗", "Multicollinearity", "reviews ↔ loves_count: r = 0.68. Consider dropping one before ML."),
        ("⭐", "Ratings", "Left-skewed — 64% of reviews are 5★. Recommendation rate is 84%."),
    ]
    for col, (icon, title, text) in zip([e1, e2, e3, e4], findings):
        with col:
            st.markdown(f"""
                <div class="insight-card" style="min-height:130px;">
                    <div class="insight-title">{icon} {title}</div>
                    <div class="insight-value" style="font-size:0.82rem; font-weight:500;
                         color:#475569; line-height:1.55;">{text}</div>
                </div>""", unsafe_allow_html=True)