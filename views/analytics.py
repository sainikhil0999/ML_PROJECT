import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import pandas as pd
import streamlit as st

from components.page_header import render_page_header
from services.analytics_service import (
    get_top_brands_by_count, get_top_brands_by_loves, get_top_brands_by_rating,
    get_category_distribution, get_avg_price_by_category, get_most_loved_products,
    get_highlights_frequency, get_flag_counts, get_rating_distribution,
    get_most_reviewed_products, get_most_recommended_products, get_skin_type_breakdown,
    get_helpfulness_leaders, get_best_reviewed_brands, get_worst_reviewed_brands,
    get_recommended_by_category, get_avg_review_rating_by_skin_type,
    get_category_vs_skin_type, get_price_distribution, get_price_by_category_box,
    get_correlation_matrix, get_reviews_vs_loves,
)
from services.data_loader import load_all_data, get_joined_reviews

TEAL = "#0f766e"
TEAL_LIGHT = "#14b8a6"
AMBER = "#f59e0b"
INDIGO = "#6366f1"
CHART_COLORS = [
    "#0f766e", "#14b8a6", "#0ea5e9", "#6366f1",
    "#f59e0b", "#ef4444", "#8b5cf6", "#10b981", "#f97316",
]


def _chart_card(title, subtitle=""):
    sub = f'<div class="chart-card-subtitle">{subtitle}</div>' if subtitle else ""
    st.markdown(f'<div class="chart-card"><div class="chart-card-title">{title}</div>{sub}', unsafe_allow_html=True)


def _close():
    st.markdown("</div>", unsafe_allow_html=True)


def _section(label):
    st.markdown(f'<div class="section-heading">{label}</div>', unsafe_allow_html=True)


def _hbar(df, x_col, y_col, color=TEAL, height=340):
    fig = px.bar(df, x=x_col, y=y_col, orientation="h", color_discrete_sequence=[color])
    fig.update_layout(height=height, margin=dict(l=0, r=20, t=10, b=10),
                      showlegend=False, yaxis_title=None, xaxis_title=None)
    fig.update_traces(hovertemplate="%{y}<br>%{x:,}<extra></extra>")
    return fig


def render():
    products_df, reviews_df = load_all_data()

    render_page_header(
        "Analytics Dashboard",
        "Explore products, reviews, and cross-table insights with interactive filters.",
    )

    # ── Filter bar ────────────────────────────────────────────────────────────
    st.markdown('<div class="filter-bar"><div class="filter-label">🔍 Filters</div>', unsafe_allow_html=True)
    f1, f2, f3, f4, f5 = st.columns([2, 2, 1.5, 1.5, 1.5])

    filtered_products = products_df.copy()
    filtered_reviews = reviews_df.copy()

    if "brand_name" in filtered_products.columns:
        all_brands = filtered_products["brand_name"].dropna().astype(str).value_counts()
        top_30 = all_brands.head(30).index.tolist()
        brands_list = sorted(all_brands.index.tolist())
        selected_brands = f1.multiselect("Brand", brands_list, default=top_30, placeholder="Select brands…")
        if selected_brands:
            filtered_products = filtered_products[filtered_products["brand_name"].astype(str).isin(selected_brands)]
            if "brand_name" in filtered_reviews.columns:
                filtered_reviews = filtered_reviews[filtered_reviews["brand_name"].astype(str).isin(selected_brands)]

    if "primary_category" in filtered_products.columns:
        categories = sorted(filtered_products["primary_category"].dropna().astype(str).unique().tolist())
        selected_cats = f2.multiselect("Category", categories, default=categories, placeholder="All categories")
        if selected_cats:
            filtered_products = filtered_products[filtered_products["primary_category"].astype(str).isin(selected_cats)]

    if "price_usd" in filtered_products.columns and not filtered_products["price_usd"].dropna().empty:
        min_p = float(filtered_products["price_usd"].dropna().min())
        max_p = float(filtered_products["price_usd"].dropna().max())
        if min_p == max_p:
            max_p = min_p + 1.0
        price_range = f3.slider("Price ($)", min_p, max_p, (min_p, max_p), step=1.0)
        filtered_products = filtered_products[filtered_products["price_usd"].between(price_range[0], price_range[1])]

    if "rating" in filtered_products.columns and not filtered_products["rating"].dropna().empty:
        min_r = float(f"{filtered_products['rating'].dropna().min():.1f}")
        max_r = float(f"{filtered_products['rating'].dropna().max():.1f}")
        if min_r == max_r:
            max_r = min_r + 0.1
        rating_range = f4.slider("Rating", min_r, max_r, (min_r, max_r), step=0.1)
        filtered_products = filtered_products[filtered_products["rating"].between(rating_range[0], rating_range[1])]

    if "skin_type" in filtered_reviews.columns:
        skin_types = sorted(filtered_reviews["skin_type"].dropna().astype(str).unique().tolist())
        selected_skin = f5.multiselect("Skin Type", skin_types, default=skin_types, placeholder="All skin types")
        if selected_skin:
            filtered_reviews = filtered_reviews[filtered_reviews["skin_type"].astype(str).isin(selected_skin)]

    st.markdown("</div>", unsafe_allow_html=True)
    st.caption(f"Showing **{len(filtered_products):,}** products · **{len(filtered_reviews):,}** reviews")

    joined_df = get_joined_reviews(filtered_products, filtered_reviews)
    tabs = st.tabs(["📦 Products", "💬 Reviews", "🔀 Cross Analysis", "📊 EDA"])

    # ══════════════════════════════════════════════════
    # TAB 1 — PRODUCTS
    # ══════════════════════════════════════════════════
    with tabs[0]:
        a1, a2 = st.columns(2)

        with a1:
            _chart_card("Top Brands by Product Count", "Sorted by number of listed products")
            df = get_top_brands_by_count(filtered_products)
            if not df.empty:
                st.plotly_chart(_hbar(df, "count", "brand_name", TEAL), use_container_width=True)
            else:
                st.info("No data")
            _close()

        with a2:
            _chart_card("Top Brands by Total Loves", "Sum of loves_count per brand")
            df = get_top_brands_by_loves(filtered_products)
            if not df.empty:
                fig = _hbar(df, "loves_count", "brand_name", TEAL_LIGHT)
                fig.update_traces(hovertemplate="%{y}<br>%{x:,.0f} loves<extra></extra>")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data")
            _close()

        b1, b2 = st.columns(2)

        with b1:
            _chart_card("Top Brands by Avg Rating", "Min 3 products per brand")
            df = get_top_brands_by_rating(filtered_products)
            if not df.empty:
                fig = _hbar(df, "avg_rating", "brand_name", AMBER)
                fig.update_layout(xaxis=dict(range=[3.5, 5.0]))
                fig.update_traces(hovertemplate="%{y}<br>⭐ %{x:.2f}<extra></extra>")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data")
            _close()

        with b2:
            _chart_card("Median Price by Category", "Median used — robust against price skew")
            df = get_avg_price_by_category(filtered_products)
            if not df.empty:
                fig = _hbar(df, "price_usd", "primary_category", INDIGO)
                fig.update_traces(hovertemplate="%{y}<br>Median $%{x:.0f}<extra></extra>")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data")
            _close()

        c1, c2 = st.columns(2)

        with c1:
            _chart_card("Most Loved Products (Top 10)", "Ranked by loves_count")
            df = get_most_loved_products(filtered_products)
            if not df.empty:
                fig = _hbar(df, "loves_count", "product_short", TEAL)
                fig.update_traces(
                    customdata=df["brand_name"],
                    hovertemplate="%{y}<br>%{x:,.0f} loves<br>Brand: %{customdata}<extra></extra>",
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data")
            _close()

        with c2:
            _chart_card("Top Product Highlights", "Most common feature tags")
            df = get_highlights_frequency(filtered_products)
            if not df.empty:
                st.plotly_chart(_hbar(df, "count", "highlight", TEAL_LIGHT), use_container_width=True)
            else:
                st.info("No data")
            _close()

        _chart_card("Product Flags", "Products with special status flags")
        df = get_flag_counts(filtered_products)
        if not df.empty:
            fig = px.bar(df, x="flag", y="count", color="count",
                         color_continuous_scale=[[0, "#e0f2fe"], [1, INDIGO]], text="count")
            fig.update_traces(textposition="outside", hovertemplate="%{x}: %{y:,}<extra></extra>")
            fig.update_layout(showlegend=False, coloraxis_showscale=False,
                               height=280, margin=dict(l=0, r=0, t=10, b=10))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No data")
        _close()

    # ══════════════════════════════════════════════════
    # TAB 2 — REVIEWS
    # ══════════════════════════════════════════════════
    with tabs[1]:
        a1, a2 = st.columns(2)

        with a1:
            _chart_card("Rating Distribution", "Note 5★ dominance — left skew")
            df = get_rating_distribution(filtered_reviews)
            if not df.empty:
                star_colors = ["#ef4444", "#f97316", "#f59e0b", "#14b8a6", "#0f766e"]
                fig = px.bar(df, x="rating", y="count", color="rating",
                             color_discrete_sequence=star_colors, text="count")
                fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside",
                                   hovertemplate="Rating %{x}★: %{y:,} reviews<extra></extra>")
                fig.update_layout(showlegend=False, height=320, margin=dict(l=0, r=0, t=10, b=10))
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data")
            _close()

        with a2:
            _chart_card("Skin Type Breakdown", "Reviewer skin type distribution")
            df = get_skin_type_breakdown(filtered_reviews)
            if not df.empty:
                fig = px.pie(df, names="skin_type", values="count", hole=0.55,
                             color_discrete_sequence=CHART_COLORS)
                fig.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10),
                                   legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5))
                fig.update_traces(textposition="inside", textinfo="percent+label",
                                   hovertemplate="%{label}: %{value:,}<extra></extra>")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data")
            _close()

        b1, b2 = st.columns(2)

        with b1:
            _chart_card("Most Reviewed Products", "Top 10 by review count")
            df = get_most_reviewed_products(filtered_reviews)
            if not df.empty:
                fig = _hbar(df, "count", "product_short", TEAL)
                fig.update_traces(hovertemplate="%{y}<br>%{x:,} reviews<extra></extra>")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data")
            _close()

        with b2:
            _chart_card("Most Recommended Products", "% recommended — min 5 reviews")
            df = get_most_recommended_products(filtered_reviews)
            if not df.empty:
                fig = _hbar(df, "recommended_pct", "product_short", "#10b981")
                fig.update_layout(xaxis=dict(ticksuffix="%", range=[0, 105]))
                fig.update_traces(
                    customdata=df["review_count"],
                    hovertemplate="%{y}<br>%{x:.1f}% recommended<br>Reviews: %{customdata:,}<extra></extra>",
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data")
            _close()

        c1, c2 = st.columns(2)

        with c1:
            _chart_card("Helpfulness Leaders", "Highest avg helpfulness score")
            df = get_helpfulness_leaders(filtered_reviews)
            if not df.empty:
                fig = _hbar(df, "helpfulness", "product_short", AMBER)
                fig.update_traces(hovertemplate="%{y}<br>Helpfulness: %{x:.3f}<extra></extra>")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data")
            _close()

        with c2:
            _chart_card("Best Reviewed Brands", "Top 10 by avg review rating — min 10 reviews")
            df = get_best_reviewed_brands(filtered_reviews)
            if not df.empty:
                fig = _hbar(df, "avg_rating", "brand_name", TEAL)
                fig.update_layout(xaxis=dict(range=[3.5, 5.05]))
                fig.update_traces(
                    customdata=df["review_count"],
                    hovertemplate="%{y}<br>⭐ %{x:.2f}<br>Reviews: %{customdata:,}<extra></extra>",
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data")
            _close()

        _chart_card("Worst Reviewed Brands", "Bottom 10 by avg review rating — min 10 reviews")
        df = get_worst_reviewed_brands(filtered_reviews)
        if not df.empty:
            fig = _hbar(df, "avg_rating", "brand_name", "#ef4444")
            fig.update_layout(xaxis=dict(range=[0, 5]))
            fig.update_traces(
                customdata=df["review_count"],
                hovertemplate="%{y}<br>⭐ %{x:.2f}<br>Reviews: %{customdata:,}<extra></extra>",
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No data")
        _close()

    # ══════════════════════════════════════════════════
    # TAB 3 — CROSS ANALYSIS
    # ══════════════════════════════════════════════════
    with tabs[2]:
        a1, a2 = st.columns(2)

        with a1:
            _chart_card("Price vs Rating", "Coloured by category — weak correlation (r ≈ 0.06)")
            if {"price_usd", "rating", "primary_category"}.issubset(filtered_products.columns):
                scatter_df = filtered_products[["price_usd", "rating", "primary_category"]].dropna()
                if len(scatter_df) > 1000:
                    scatter_df = scatter_df.sample(1000, random_state=42)
                if not scatter_df.empty:
                    fig = px.scatter(scatter_df, x="price_usd", y="rating", color="primary_category",
                                     color_discrete_sequence=CHART_COLORS, opacity=0.65)
                    fig.update_traces(marker=dict(size=5),
                                       hovertemplate="$%{x}<br>⭐ %{y:.2f}<extra></extra>")
                    fig.update_layout(height=340, margin=dict(l=0, r=0, t=10, b=10))
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No data")
            _close()

        with a2:
            _chart_card("Reviews vs Loves Count", "Strong correlation (r ≈ 0.68) — multicollinearity!")
            rv_df = get_reviews_vs_loves(filtered_products)
            if not rv_df.empty:
                fig = px.scatter(rv_df, x="reviews", y="loves_count",
                                 color="primary_category" if "primary_category" in rv_df.columns else None,
                                 color_discrete_sequence=CHART_COLORS, opacity=0.65,
                                 hover_name="product_name" if "product_name" in rv_df.columns else None)
                fig.update_traces(marker=dict(size=5))
                fig.update_layout(height=340, margin=dict(l=0, r=0, t=10, b=10))
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data")
            _close()

        b1, b2 = st.columns(2)

        with b1:
            _chart_card("Recommended % by Category", "% of reviews where is_recommended = True")
            df = get_recommended_by_category(joined_df)
            if not df.empty:
                fig = px.bar(df.sort_values("recommended_pct"), x="recommended_pct", y="primary_category",
                             orientation="h", color="recommended_pct",
                             color_continuous_scale=[[0, "#fde68a"], [1, "#10b981"]], text="recommended_pct")
                fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside",
                                   hovertemplate="%{y}: %{x:.1f}%<extra></extra>")
                fig.update_layout(showlegend=False, coloraxis_showscale=False,
                                   xaxis=dict(ticksuffix="%", range=[0, 108]),
                                   height=320, margin=dict(l=0, r=60, t=10, b=10))
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No joined data")
            _close()

        with b2:
            _chart_card("Avg Review Rating by Skin Type", "Does skin type affect how users rate products?")
            df = get_avg_review_rating_by_skin_type(filtered_reviews)
            if not df.empty:
                fig = px.bar(df.sort_values("avg_rating"), x="avg_rating", y="skin_type",
                             orientation="h", color="avg_rating",
                             color_continuous_scale=[[0, "#fde68a"], [1, TEAL]], text="avg_rating")
                fig.update_traces(texttemplate="⭐ %{text:.2f}", textposition="outside",
                                   hovertemplate="%{y}: ⭐ %{x:.2f}<extra></extra>")
                fig.update_layout(showlegend=False, coloraxis_showscale=False,
                                   xaxis=dict(range=[3.5, 5.1]),
                                   height=320, margin=dict(l=0, r=60, t=10, b=10))
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data")
            _close()

        _chart_card("Category × Skin Type", "How different skin types engage with each category")
        df = get_category_vs_skin_type(joined_df)
        if not df.empty:
            fig = px.bar(df, x="primary_category", y="count", color="skin_type",
                         barmode="group", color_discrete_sequence=CHART_COLORS)
            fig.update_layout(height=360, margin=dict(l=0, r=0, t=10, b=10),
                               legend=dict(title=None, orientation="h", y=-0.15, xanchor="center", x=0.5))
            fig.update_traces(hovertemplate="%{x}<br>%{fullData.name}: %{y:,}<extra></extra>")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No joined data")
        _close()

    # ══════════════════════════════════════════════════
    # TAB 4 — EDA
    # ══════════════════════════════════════════════════
    with tabs[3]:
        _section("Distribution Analysis")
        d1, d2 = st.columns(2)

        with d1:
            _chart_card("Price Distribution", "Right-skewed — log scale reveals true shape")
            price_data = get_price_distribution(filtered_products)
            if not price_data.empty:
                log_scale = st.toggle("Log scale", value=False, key="price_log")
                plot_data = np.log1p(price_data) if log_scale else price_data
                x_label = "log(price_usd + 1)" if log_scale else "price_usd ($)"
                fig = go.Figure(go.Histogram(
                    x=plot_data, nbinsx=50, marker_color=TEAL, opacity=0.85,
                    hovertemplate="Price: %{x}<br>Count: %{y}<extra></extra>",
                ))
                fig.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=10),
                                   xaxis_title=x_label, yaxis_title="Count", bargap=0.05)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No price data")
            _close()

        with d2:
            _chart_card("Price by Category (Box Plot)", "Outliers and spread per category")
            box_df = get_price_by_category_box(filtered_products)
            if not box_df.empty:
                fig = px.box(box_df, x="primary_category", y="price_usd",
                             color="primary_category", color_discrete_sequence=CHART_COLORS, points=False)
                fig.update_layout(showlegend=False, height=320,
                                   margin=dict(l=0, r=0, t=10, b=10),
                                   xaxis_title=None, yaxis_title="Price ($)")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No data")
            _close()

        _section("Correlation Analysis")
        e1, e2 = st.columns(2)

        with e1:
            _chart_card("Correlation Heatmap", "reviews ↔ loves_count: r = 0.68 — multicollinearity risk")
            corr_df = get_correlation_matrix(filtered_products)
            if not corr_df.empty:
                labels = list(corr_df.columns)
                z = corr_df.values
                text = [[f"{v:.2f}" for v in row] for row in z]
                fig = go.Figure(go.Heatmap(
                    z=z, x=labels, y=labels, text=text, texttemplate="%{text}",
                    colorscale=[[0.0, "#ef4444"], [0.5, "#f8fafc"], [1.0, TEAL]],
                    zmid=0, zmin=-1, zmax=1, showscale=True,
                    hovertemplate="%{y} ↔ %{x}<br>r = %{z:.3f}<extra></extra>",
                ))
                fig.update_layout(height=340, margin=dict(l=0, r=0, t=10, b=10),
                                   xaxis=dict(tickangle=-30))
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Not enough numeric columns")
            _close()

        with e2:
            _chart_card("Descriptive Statistics", "Mean vs median gap = skewness indicator")
            cols = [c for c in ["price_usd", "rating", "reviews", "loves_count"] if c in filtered_products.columns]
            if cols:
                stats = filtered_products[cols].agg(["mean", "median", "std", "min", "max"]).T
                stats = stats.round(2).reset_index()
                stats.columns = ["Column", "Mean", "Median", "Std Dev", "Min", "Max"]
                st.dataframe(stats, use_container_width=True, hide_index=True, height=320,
                             column_config={
                                 "Mean": st.column_config.NumberColumn(format="%.2f"),
                                 "Median": st.column_config.NumberColumn(format="%.2f"),
                                 "Std Dev": st.column_config.NumberColumn(format="%.2f"),
                                 "Min": st.column_config.NumberColumn(format="%.2f"),
                                 "Max": st.column_config.NumberColumn(format="%.2f"),
                             })
            else:
                st.info("No numeric columns")
            _close()

        _section("Missing Values")
        _chart_card("Missing Value % by Column (Products)", "Red = >90% (drop), Orange = notable, Grey = manageable")
        all_missing = (filtered_products.isnull().mean() * 100).reset_index()
        all_missing.columns = ["column", "missing_pct"]
        all_missing = all_missing[all_missing["missing_pct"] > 0].sort_values("missing_pct", ascending=False).head(15)
        if not all_missing.empty:
            all_missing["missing_pct"] = all_missing["missing_pct"].round(1)
            bar_colors = ["#ef4444" if v > 90 else "#f59e0b" if v > 40 else "#94a3b8" for v in all_missing["missing_pct"]]
            fig = go.Figure(go.Bar(
                x=all_missing["missing_pct"], y=all_missing["column"], orientation="h",
                marker_color=bar_colors,
                text=[f"{v}%" for v in all_missing["missing_pct"]],
                textposition="outside",
                hovertemplate="%{y}: %{x}% missing<extra></extra>",
            ))
            fig.update_layout(height=400, margin=dict(l=0, r=60, t=10, b=10),
                               xaxis=dict(ticksuffix="%", range=[0, 110]))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No missing values in filtered data")
        _close()