import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# ── Plotly custom theme ────────────────────────────────────────────────────────
TEAL = "#0f766e"
TEAL_LIGHT = "#14b8a6"
SLATE = "#0f172a"
MUTED = "#64748b"

CHART_COLORS = [
    "#0f766e", "#14b8a6", "#0ea5e9", "#6366f1",
    "#f59e0b", "#ef4444", "#8b5cf6", "#10b981", "#f97316",
]

pio.templates["dermasense"] = go.layout.Template(
    layout=go.Layout(
        font=dict(family="Inter, sans-serif", color=SLATE, size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=CHART_COLORS,
        margin=dict(l=10, r=10, t=30, b=10),
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            showline=False,
            tickfont=dict(size=12, color=MUTED),
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="rgba(100,116,139,0.10)",
            zeroline=False,
            showline=False,
            tickfont=dict(size=12, color=MUTED),
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            borderwidth=0,
            font=dict(size=12),
        ),
        bargap=0.25,
    )
)
pio.templates.default = "dermasense"


def apply_global_styles():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .stApp {
            background: #f8fafc;
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0f172a 0%, #111827 100%);
        }
        section[data-testid="stSidebar"] * {
            color: #f8fafc !important;
        }

        .brand-block {
            background: linear-gradient(135deg, #0f766e 0%, #14b8a6 100%);
            padding: 18px;
            border-radius: 16px;
            margin-bottom: 16px;
            box-shadow: 0 8px 20px rgba(20,184,166,0.20);
        }
        .brand-title {
            font-size: 1.25rem;
            font-weight: 800;
            color: white !important;
            letter-spacing: 0.3px;
        }
        .brand-subtitle {
            font-size: 0.7rem;
            letter-spacing: 1.6px;
            opacity: 0.9;
            color: #d1fae5 !important;
            margin-top: 3px;
        }

        .page-hero {
            background: linear-gradient(135deg, rgba(15,118,110,0.07), rgba(99,102,241,0.05));
            border: 1px solid rgba(15,118,110,0.12);
            border-radius: 20px;
            padding: 22px 26px;
            margin-bottom: 20px;
        }
        .page-hero h1 { margin: 0; color: #0f172a; font-size: 1.6rem; font-weight: 800; }
        .page-hero p { margin: 6px 0 0; color: #475569; font-size: 0.95rem; line-height: 1.6; }

        .metric-card {
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 16px;
            padding: 16px 18px;
            box-shadow: 0 2px 8px rgba(15,23,42,0.04);
        }
        .metric-label {
            font-size: 0.78rem;
            color: #64748b;
            font-weight: 600;
            letter-spacing: 0.3px;
            margin-bottom: 6px;
            text-transform: uppercase;
        }
        .metric-value {
            font-size: 1.5rem;
            font-weight: 800;
            color: #0f172a;
            line-height: 1.2;
        }

        .chart-card {
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 18px;
            padding: 18px 18px 6px 18px;
            box-shadow: 0 2px 8px rgba(15,23,42,0.04);
            margin-bottom: 16px;
        }
        .chart-card-title {
            font-size: 0.95rem;
            font-weight: 700;
            color: #0f172a;
            margin-bottom: 4px;
        }
        .chart-card-subtitle {
            font-size: 0.78rem;
            color: #94a3b8;
            margin-bottom: 10px;
        }

        .module-card {
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 18px;
            padding: 20px;
            min-height: 160px;
            box-shadow: 0 2px 8px rgba(15,23,42,0.04);
        }
        .module-badge-active {
            display: inline-block;
            font-size: 0.68rem;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 999px;
            background: rgba(16,185,129,0.10);
            color: #065f46;
            margin-bottom: 10px;
        }
        .module-badge-soon {
            display: inline-block;
            font-size: 0.68rem;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 999px;
            background: rgba(245,158,11,0.10);
            color: #92400e;
            margin-bottom: 10px;
        }
        .module-title { font-size: 1rem; font-weight: 800; color: #0f172a; margin-bottom: 8px; }
        .module-text { color: #64748b; font-size: 0.88rem; line-height: 1.6; }

        .insight-card {
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 14px;
            padding: 14px 16px;
            box-shadow: 0 2px 6px rgba(15,23,42,0.03);
            height: 100%;
        }
        .insight-title {
            font-size: 0.72rem;
            color: #94a3b8;
            font-weight: 700;
            margin-bottom: 6px;
            text-transform: uppercase;
            letter-spacing: 0.6px;
        }
        .insight-value { font-size: 0.92rem; font-weight: 700; color: #0f172a; line-height: 1.45; }

        .coming-soon-card {
            border: 1px solid #e2e8f0;
            border-radius: 24px;
            padding: 48px 40px;
            text-align: center;
            background: white;
            box-shadow: 0 4px 20px rgba(15,23,42,0.05);
        }
        .coming-soon-badge {
            display: inline-block;
            padding: 6px 14px;
            border-radius: 999px;
            border: 1px solid #e2e8f0;
            font-size: 0.75rem;
            font-weight: 700;
            margin-bottom: 18px;
            background: #f8fafc;
            color: #475569;
        }

        .section-heading {
            font-size: 1rem;
            font-weight: 700;
            color: #0f172a;
            margin: 24px 0 12px;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .section-heading::after {
            content: '';
            flex: 1;
            height: 1px;
            background: #e2e8f0;
        }

        .filter-bar {
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 16px;
            padding: 14px 18px;
            margin-bottom: 18px;
            box-shadow: 0 1px 4px rgba(15,23,42,0.03);
        }
        .filter-label {
            font-size: 0.72rem;
            font-weight: 700;
            color: #94a3b8;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 10px;
        }

        div[data-baseweb="tab-list"] { gap: 6px; background: transparent; }
        button[data-baseweb="tab"] {
            border-radius: 12px !important;
            background: white !important;
            border: 1px solid #e2e8f0 !important;
            padding: 8px 18px !important;
            font-weight: 600 !important;
            font-size: 0.88rem !important;
            color: #475569 !important;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            background: linear-gradient(135deg, #0f766e 0%, #14b8a6 100%) !important;
            color: white !important;
            border-color: transparent !important;
        }

        .modebar { display: none !important; }
        .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )