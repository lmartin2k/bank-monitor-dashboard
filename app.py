import base64
import os
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

# ==========================================
# LOGO DISCOVERY & PAGE CONFIGURATION
# ==========================================
def find_asset(candidates):
    for path in candidates:
        if os.path.exists(path):
            return path
    return None

# Prefer SVG (infinite resolution) or high-DPI PNG for the header; PNG for browser favicon
LOGO_PATH = find_asset([
    "logo.svg",
    "assets/logo.svg",
    "logo.png",
    "assets/logo.png",
    "logo_horizontal.svg",
    "assets/logo_horizontal.svg",
    "logo.jpg",
    "assets/logo.jpg",
])
FAVICON_PATH = find_asset([
    "favicon.png",
    "assets/favicon.png",
    "logo.png",
    "assets/logo.png",
])
IS_HORIZONTAL_LOGO = bool(LOGO_PATH and "horizontal" in os.path.basename(LOGO_PATH).lower())
PAGE_ICON = FAVICON_PATH if FAVICON_PATH else "⚙️"

st.set_page_config(
    page_title="Short Line Advisors | Bank & Digital Rail Monitor",
    page_icon=PAGE_ICON,
    layout="wide",
)

DB_PATH = "call_reports.db"

# ==========================================
# BRAND COLORS & INLINE MONO SVG ICONS
# (High-Contrast Short Line Advisors Palette)
# ==========================================
CHARCOAL = "#1D262F"        # Exact extracted logo foreground color
SLATE_BLUE = "#2B3F54"      # Harmonized slate-navy derived from #1D262F
MED_DARK_BLUE = "#243A52"   # High-contrast primary label color
BLUE_GREY = "#4A6572"       # Secondary label color
STEEL_BLUE = "#3D5A73"      # Complementary steel blue
BORDER_GREY = "#B0BEC5"
WHITE = "#FFFFFF"
MIDNIGHT_NAVY = "#141D26"
ICE_BLUE_BG = "#EFF3F6"     # Exact extracted logo background tint
ICE_BLUE_HOVER = "#E2E9EE"

PASTEL_PRIMARY_PALETTE = [
    "#2B3F54",
    "#E05A4F",
    "#E5A93B",
    "#4DA674",
    "#7C6F99",
]

ICON_BANK = f"""
<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{SLATE_BLUE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 8px;">
  <polygon points="12 2 2 7 22 7 12 2"></polygon>
  <line x1="6" y1="7" x2="6" y2="18"></line>
  <line x1="10" y1="7" x2="10" y2="18"></line>
  <line x1="14" y1="7" x2="14" y2="18"></line>
  <line x1="18" y1="7" x2="18" y2="18"></line>
  <rect x="3" y="18" width="18" height="3"></rect>
</svg>
"""

ICON_GEAR = f"""
<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{CHARCOAL}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 8px;">
  <circle cx="12" cy="12" r="3"></circle>
  <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"></path>
</svg>
"""

ICON_CHAIN = f"""
<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{SLATE_BLUE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 8px;">
  <path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"></path>
  <path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"></path>
</svg>
"""

ICON_DOLLAR = f"""
<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{SLATE_BLUE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 8px;">
  <circle cx="12" cy="12" r="9"></circle>
  <path d="M15 9.5a3 3 0 0 0-6 0c0 3 6 2 6 5a3 3 0 0 1-6 0"></path>
  <line x1="12" y1="6" x2="12" y2="18"></line>
</svg>
"""

ICON_TARGET = f"""
<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{SLATE_BLUE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 8px;">
  <circle cx="12" cy="12" r="9"></circle>
  <circle cx="12" cy="12" r="5"></circle>
  <circle cx="12" cy="12" r="1.5"></circle>
</svg>
"""

ICON_GLOBE = f"""
<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{SLATE_BLUE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 8px;">
  <circle cx="12" cy="12" r="10"></circle>
  <line x1="2" y1="12" x2="22" y2="12"></line>
  <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path>
</svg>
"""

ICON_PULSE = f"""
<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{SLATE_BLUE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 8px;">
  <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
</svg>
"""

ICON_LAYERS = f"""
<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{SLATE_BLUE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align: middle; margin-right: 8px;">
  <polygon points="12 2 2 7 12 12 22 7 12 2"></polygon>
  <polyline points="2 17 12 22 22 17"></polyline>
  <polyline points="2 12 12 17 22 12"></polyline>
</svg>
"""

# ==========================================
# CUSTOM CSS: HIGH-CONTRAST WHITE, SLATE BLUE & BLUE-GREY THEME
# ==========================================
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&family=Playfair+Display:wght@500;600&display=swap');

    html, body, [class*="css"], .stApp {{
        background-color: {WHITE} !important;
        color: {CHARCOAL} !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 400;
    }}

    h1 {{
        font-family: 'Inter', sans-serif !important;
        font-weight: 700 !important;
        color: {CHARCOAL} !important;
        letter-spacing: -0.02em;
        margin-bottom: 0.1rem !important;
    }}

    h2, h3, .sla-subheader {{
        font-family: 'Playfair Display', serif !important;
        font-weight: 600 !important;
        color: {SLATE_BLUE} !important;
        letter-spacing: 0.01em;
    }}

    .sla-header-box {{
        border-bottom: 2px solid {CHARCOAL};
        padding-bottom: 12px;
        margin-bottom: 18px;
    }}
    .sla-logo-wrap {{
        display: flex;
        align-items: center;
        justify-content: flex-start;
        padding-top: 4px;
    }}
    .sla-logo-wrap img {{
        max-height: 86px;
        max-width: 100%;
        object-fit: contain;
    }}
    .sla-footer {{
        margin-top: 32px;
        padding-top: 12px;
        border-top: 1px solid #CBD5E1;
        font-size: 0.80rem;
        color: #4A6572;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
    .sla-tagline {{
        font-family: 'Playfair Display', serif;
        font-weight: 600;
        font-size: 1.15rem;
        color: {SLATE_BLUE};
        margin-top: 2px;
    }}
    .sla-sources {{
        font-size: 0.85rem;
        font-weight: 500;
        color: {MED_DARK_BLUE};
        margin-top: 4px;
    }}

    .sla-section-title {{
        font-family: 'Playfair Display', serif;
        font-weight: 600;
        font-size: 1.35rem;
        color: {CHARCOAL};
        border-left: 4px solid {SLATE_BLUE};
        padding-left: 12px;
        margin: 8px 0 16px 0;
    }}

    .sla-focal-label {{
        font-family: 'Inter', sans-serif;
        font-weight: 700;
        font-size: 0.85rem;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: {SLATE_BLUE};
        margin: 12px 0 6px 0;
    }}

    label, .stSelectbox label, .stNumberInput label, .stSlider label,
    div[data-testid="stWidgetLabel"] p {{
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        color: {MED_DARK_BLUE} !important;
        font-size: 0.88rem !important;
    }}

    .stSelectbox div[data-baseweb="select"],
    .stSelectbox div[data-baseweb="select"] > div,
    .stSelectbox div[data-baseweb="select"] > div > div,
    .stNumberInput div[data-baseweb="input"],
    .stNumberInput div[data-baseweb="input"] > div,
    .stNumberInput div[data-baseweb="base-input"] {{
        background-color: #FFFFFF !important;
        color: #1A1A1A !important;
    }}
    .stSelectbox div[data-baseweb="select"] > div,
    .stNumberInput div[data-baseweb="input"] > div {{
        border: 1.5px solid #94A3B8 !important;
        border-radius: 5px !important;
    }}
    .stSelectbox div[data-baseweb="select"] > div:hover,
    .stNumberInput div[data-baseweb="input"] > div:hover {{
        border-color: #1E3A5F !important;
    }}
    .stSelectbox div[data-baseweb="select"] *,
    .stNumberInput input,
    .stNumberInput button {{
        color: #1A1A1A !important;
        fill: #1A1A1A !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 500 !important;
    }}
    .stNumberInput button {{
        background-color: #F8FAFC !important;
    }}

    div[data-testid="stNumberInput"] div[data-baseweb="input"],
    div[data-testid="stNumberInput"] div[data-baseweb="input"] > div,
    div[data-testid="stNumberInput"] div[data-baseweb="base-input"],
    div[data-testid="stNumberInput"] div[data-baseweb="base-input"] > div,
    div[data-testid="stNumberInput"] input {{
        background-color: #FFFFFF !important;
        color: #1A1A1A !important;
        -webkit-text-fill-color: #1A1A1A !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 500 !important;
    }}
    div[data-testid="stNumberInput"] div[data-baseweb="input"] {{
        border: 1.5px solid #94A3B8 !important;
        border-radius: 5px !important;
    }}
    div[data-testid="stNumberInput"] div[data-baseweb="input"]:hover,
    div[data-testid="stNumberInput"] div[data-baseweb="input"]:focus-within {{
        border-color: #1E3A5F !important;
    }}
    div[data-testid="stNumberInput"] button,
    div[data-testid="stNumberInputStepDown"],
    div[data-testid="stNumberInputStepUp"] {{
        background-color: #F8FAFC !important;
        color: #1A1A1A !important;
        border-color: #CBD5E1 !important;
    }}
    div[data-testid="stNumberInput"] button svg {{
        fill: #1A1A1A !important;
        color: #1A1A1A !important;
    }}

    div[data-baseweb="popover"],
    div[data-baseweb="popover"] > div,
    div[data-baseweb="menu"],
    ul[data-baseweb="menu"],
    ul[role="listbox"] {{
        background-color: #FFFFFF !important;
        color: #1A1A1A !important;
        border-color: #94A3B8 !important;
    }}
    ul[role="listbox"] li,
    ul[role="listbox"] li *,
    div[role="option"],
    div[role="option"] * {{
        background-color: #FFFFFF !important;
        color: #1A1A1A !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 500 !important;
    }}
    ul[role="listbox"] li:hover,
    ul[role="listbox"] li:hover *,
    div[role="option"]:hover,
    div[role="option"]:hover *,
    ul[role="listbox"] li[aria-selected="true"],
    ul[role="listbox"] li[aria-selected="true"] *,
    div[role="option"][aria-selected="true"],
    div[role="option"][aria-selected="true"] * {{
        background-color: #EBF1F6 !important;
        color: #1E3A5F !important;
        font-weight: 600 !important;
    }}

    div[data-testid="stTickBarMin"],
    div[data-testid="stTickBarMax"],
    div[data-testid="stThumbValue"] {{
        color: {BLUE_GREY} !important;
        font-weight: 600 !important;
    }}

    div[data-testid="stMetric"] {{
        background-color: {ICE_BLUE_BG} !important;
        border: 1px solid {BORDER_GREY} !important;
        border-top: 3px solid {SLATE_BLUE} !important;
        border-radius: 4px !important;
        padding: 12px 16px !important;
    }}
    div[data-testid="stMetricLabel"], div[data-testid="stMetricLabel"] p {{
        font-family: 'Inter', sans-serif !important;
        font-weight: 700 !important;
        color: {MED_DARK_BLUE} !important;
        text-transform: uppercase;
        font-size: 0.78rem !important;
        letter-spacing: 0.04em;
    }}
    div[data-testid="stMetricValue"] {{
        font-family: 'Inter', sans-serif !important;
        font-weight: 700 !important;
        color: {CHARCOAL} !important;
    }}

    button[data-baseweb="tab"] {{
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        color: {MED_DARK_BLUE} !important;
        background-color: transparent !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: {SLATE_BLUE} !important;
        border-bottom: 3px solid {SLATE_BLUE} !important;
    }}

    div[data-testid="stExpander"] {{
        background-color: {WHITE} !important;
        border: 1px solid {BORDER_GREY} !important;
        border-radius: 6px !important;
        overflow: hidden;
    }}
    div[data-testid="stExpander"] details summary {{
        background-color: {ICE_BLUE_BG} !important;
        color: {MED_DARK_BLUE} !important;
        padding: 10px 14px !important;
    }}
    div[data-testid="stExpander"] details summary:hover {{
        background-color: {ICE_BLUE_HOVER} !important;
    }}
    div[data-testid="stExpander"] details summary p,
    div[data-testid="stExpander"] details summary span,
    div[data-testid="stExpander"] details summary svg {{
        color: {MED_DARK_BLUE} !important;
        fill: {MED_DARK_BLUE} !important;
        font-weight: 600 !important;
    }}

    .stDownloadButton button {{
        background-color: {SLATE_BLUE} !important;
        color: {WHITE} !important;
        border: none !important;
        font-weight: 600 !important;
    }}
    .stDownloadButton button:hover {{
        background-color: {MED_DARK_BLUE} !important;
    }}

    .stCaption, small, p {{
        color: {BLUE_GREY};
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# HELPER: APPLY SHORT LINE ADVISORS CHART THEME
# ==========================================
def style_sla_chart(fig):
    fig.update_layout(
        plot_bgcolor=WHITE,
        paper_bgcolor=WHITE,
        font=dict(family="Inter, sans-serif", color=MED_DARK_BLUE, size=12),
        title_font=dict(
            family="Playfair Display, serif", color=CHARCOAL, size=17
        ),
        legend=dict(
            bgcolor="#F8FAFC",
            bordercolor=MED_DARK_BLUE,
            borderwidth=1,
            font=dict(family="Inter, sans-serif", color=MIDNIGHT_NAVY, size=12),
            title=dict(
                font=dict(
                    family="Inter, sans-serif", color=MIDNIGHT_NAVY, size=13
                )
            ),
        ),
        xaxis=dict(
            showgrid=False,
            linecolor=CHARCOAL,
            linewidth=1,
            title_font=dict(color=MED_DARK_BLUE),
            tickfont=dict(color=MED_DARK_BLUE),
        ),
        yaxis=dict(
            gridcolor="#E2E8F0",
            linecolor=CHARCOAL,
            linewidth=1,
            title_font=dict(color=MED_DARK_BLUE),
            tickfont=dict(color=MED_DARK_BLUE),
        ),
        margin=dict(t=55, b=40, l=45, r=25),
    )
    return fig


def render_logo_html(logo_path):
    """Renders PNG, JPG, or SVG cleanly inside a constrained flex box."""
    ext = os.path.splitext(logo_path)[1].lower()
    with open(logo_path, "rb") as fh:
        b64 = base64.b64encode(fh.read()).decode("utf-8")
    mime = (
        "image/svg+xml"
        if ext == ".svg"
        else ("image/jpeg" if ext in (".jpg", ".jpeg") else "image/png")
    )
    return (
        f'<div class="sla-logo-wrap">'
        f'<img src="data:{mime};base64,{b64}" alt="Company Logo" />'
        f'</div>'
    )


# ==========================================
# DATA LOADING (CACHED FOR SPEED)
# ==========================================
@st.cache_data(ttl=3600)
def run_query(query, params=()):
    """Opens SQLite in fast read-only URI mode and returns a DataFrame."""
    with sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True) as conn:
        return pd.read_sql_query(query, conn, params=params)


@st.cache_data(ttl=3600)
def get_available_quarters():
    df = run_query(
        "SELECT DISTINCT report_date FROM quarterly_metrics ORDER BY report_date DESC"
    )
    return df["report_date"].tolist()


@st.cache_data(ttl=3600)
def get_available_states():
    df = run_query(
        "SELECT DISTINCT state FROM banks WHERE state IS NOT NULL AND TRIM(state) != '' ORDER BY state ASC"
    )
    return df["state"].tolist()


@st.cache_data(ttl=3600)
def get_metrics_columns():
    df = run_query("PRAGMA table_info(quarterly_metrics)")
    return set(df["name"].tolist())


def safe_col_sql(available_cols, col_name, expr_if_present, fallback_sql="NULL"):
    return expr_if_present if col_name in available_cols else fallback_sql


# ==========================================
# HEADER BANNER (AUTO-SUPPORTS logo.svg, logo.png & logo_horizontal.svg)
# ==========================================
if LOGO_PATH and IS_HORIZONTAL_LOGO:
    st.markdown(
        f"""
        <div class="sla-header-box" style="display:flex;flex-direction:column;gap:6px;">
            <div class="sla-logo-wrap">{render_logo_html(LOGO_PATH)}</div>
            <div class="sla-sources">
                Data Sources: FFIEC Central Data Repository (Call Reports) &amp; Regulated Digital Dollar Disclosures
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    col_logo, col_title = st.columns([1.0, 7.0], vertical_alignment="center")
    with col_logo:
        if LOGO_PATH:
            st.markdown(render_logo_html(LOGO_PATH), unsafe_allow_html=True)
        else:
            st.markdown(
                f"""
                <div style="width:76px;height:76px;border-radius:50%;border:3px solid {CHARCOAL};display:flex;align-items:center;justify-content:center;background:{ICE_BLUE_BG};margin-top:4px;">
                    <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="{CHARCOAL}" stroke-width="1.8">
                        <polygon points="12 2 2 7 22 7 12 2"></polygon>
                        <line x1="6" y1="7" x2="6" y2="18"></line>
                        <line x1="10" y1="7" x2="10" y2="18"></line>
                        <line x1="14" y1="7" x2="14" y2="18"></line>
                        <line x1="18" y1="7" x2="18" y2="18"></line>
                        <rect x="3" y="18" width="18" height="3"></rect>
                    </svg>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_title:
        st.markdown(
            """
            <div class="sla-header-box">
                <h1>SHORT LINE ADVISORS</h1>
                <div class="sla-tagline">Bank Surveillance &amp; Modern Payment Rail Intelligence</div>
                <div class="sla-sources">
                    Data Sources: FFIEC Central Data Repository (Call Reports) &amp; Regulated Digital Dollar Disclosures
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

quarters = get_available_quarters()
if not quarters:
    st.error(
        "No data found in call_reports.db. Run 1_download_data.py and 2_build_database.py first."
    )
    st.stop()

avail_cols = get_metrics_columns()
states_list = get_available_states()

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📊 Industry Pulse & Screener",
        "🏦 Single-Bank 12Q Trajectory",
        "🪙 Stablecoins & Deposit Tokens",
        "🎯 Brokered Deposit Targets",
        "🌍 International & Trade Finance",
    ]
)

# ==========================================
# TAB 1: INDUSTRY PULSE & TROUBLED-BANK SCREENER
# ==========================================
with tab1:
    st.markdown(
        f'<div class="sla-section-title">{ICON_BANK}Banking Industry Pulse &amp; Troubled-Bank Surveillance</div>',
        unsafe_allow_html=True,
    )

    sub_ind, sub_scr = st.tabs(
        [
            "1. Industry & Peer-Tier Trends",
            "2. Troubled-Bank Screener (Regulatory & Private-Analyst Proxies)",
        ]
    )

    # ------------------------------------------
    # SUB-TAB 1A: INDUSTRY & PEER-TIER TRENDS
    # ------------------------------------------
    with sub_ind:
        ind_q = st.selectbox(
            "Snapshot Quarter (KPI Strip & Peer-Tier Scorecard)",
            quarters,
            index=0,
            key="t1a_q",
        )

        tier_sql = safe_col_sql(
            avail_cols,
            "asset_tier",
            "asset_tier",
            "CASE WHEN total_assets >= 100000000 THEN 'Large / G-SIB (>$100B)' "
            "WHEN total_assets >= 10000000 THEN 'Regional ($10B-$100B)' "
            "ELSE 'Community (<$10B)' END",
        )
        rotce_ind_sql = safe_col_sql(avail_cols, "rotce", "rotce * 100", "NULL")
        ppnr_ind_sql = safe_col_sql(avail_cols, "ppnr_to_assets", "ppnr_to_assets * 100", "NULL")
        cod_ind_sql = safe_col_sql(avail_cols, "cost_of_deposits", "cost_of_deposits * 100", "NULL")
        nib_ind_sql = safe_col_sql(avail_cols, "nib_to_deposits", "nib_to_deposits * 100", "NULL")
        nco_ind_sql = safe_col_sql(avail_cols, "nco_rate", "nco_rate * 100", "NULL")
        ndfi_u_ind_sql = safe_col_sql(avail_cols, "ndfi_unused_commitments", "COALESCE(ndfi_unused_commitments, 0)", "0")

        ind_raw = run_query(
            f"""
            SELECT report_date,
                   {tier_sql} AS asset_tier,
                   total_assets / 1e9 AS assets_t,
                   total_deposits / 1e9 AS deposits_t,
                   total_unrealized_gl / 1e6 AS unrl_gl_b,
                   (COALESCE(ndfi_loans, 0) + {ndfi_u_ind_sql}) / 1e6 AS ndfi_exp_b,
                   COALESCE(brokered_deposits, 0) / 1e6 AS brokered_b,
                   roa * 100 AS roa_pct,
                   {rotce_ind_sql} AS rotce_pct,
                   {ppnr_ind_sql} AS ppnr_pct,
                   nim * 100 AS nim_pct,
                   {cod_ind_sql} AS cod_pct,
                   npa_to_assets * 100 AS npa_pct,
                   {nco_ind_sql} AS nco_pct,
                   cre_to_tier1_plus_acl * 100 AS cre_pct,
                   loans_to_deposits * 100 AS ltd_pct,
                   uninsured_ratio * 100 AS uninsured_pct,
                   {nib_ind_sql} AS nib_pct
            FROM quarterly_metrics
            ORDER BY report_date ASC
            """
        )

        if ind_raw.empty:
            st.info("No industry data available. Rebuild `call_reports.db` first.")
        else:
            snap = ind_raw[ind_raw["report_date"] == ind_q]

            # Top KPI Strip
            ik1, ik2, ik3, ik4, ik5 = st.columns(5)
            ik1.metric("U.S. Banking Assets", f"${snap['assets_t'].sum():,.2f} T")
            ik2.metric("Total U.S. Deposits", f"${snap['deposits_t'].sum():,.2f} T")
            ik3.metric("Industry Median NIM", f"{snap['nim_pct'].median():.2f}%")
            ik4.metric("Industry Median ROA", f"{snap['roa_pct'].median():.2f}%")
            ik5.metric("System Unrl AFS+HTM G/L", f"${snap['unrl_gl_b'].sum():,.1f} B")

            # Peer-Tier Scorecard Table
            tier_order = [
                "Large / G-SIB (>$100B)",
                "Regional ($10B-$100B)",
                "Community (<$10B)",
            ]
            tier_summary = (
                snap.groupby("asset_tier")
                .agg(
                    Banks=("assets_t", "count"),
                    Combined_Assets_T=("assets_t", "sum"),
                    Med_ROA=("roa_pct", "median"),
                    Med_ROTCE=("rotce_pct", "median"),
                    Med_NIM=("nim_pct", "median"),
                    Med_COD=("cod_pct", "median"),
                    Med_LTD=("ltd_pct", "median"),
                    Med_NIB=("nib_pct", "median"),
                    Med_Uninsured=("uninsured_pct", "median"),
                    Med_CRE=("cre_pct", "median"),
                    Med_NPA=("npa_pct", "median"),
                )
                .reindex([t for t in tier_order if t in snap["asset_tier"].unique()])
                .reset_index()
            )
            tier_summary.columns = [
                "Asset Tier",
                "Institutions",
                "Assets ($T)",
                "Med. ROA (%)",
                "Med. ROTCE (%)",
                "Med. NIM (%)",
                "Med. Cost of Dep (%)",
                "Med. Loans/Dep (%)",
                "Med. NIB (%)",
                "Med. Uninsured (%)",
                "Med. CRE/Cap (%)",
                "Med. NPA (%)",
            ]
            st.dataframe(
                tier_summary.style.format(
                    {
                        "Institutions": "{:,}",
                        "Assets ($T)": "${:,.2f}",
                        "Med. ROA (%)": "{:.2f}",
                        "Med. ROTCE (%)": "{:.1f}",
                        "Med. NIM (%)": "{:.2f}",
                        "Med. Cost of Dep (%)": "{:.2f}",
                        "Med. Loans/Dep (%)": "{:.1f}",
                        "Med. NIB (%)": "{:.1f}",
                        "Med. Uninsured (%)": "{:.1f}",
                        "Med. CRE/Cap (%)": "{:.0f}",
                        "Med. NPA (%)": "{:.2f}",
                    },
                    na_rep="—",
                ),
                use_container_width=True,
                hide_index=True,
            )

            # Compute 12Q Medians & Aggregates by Peer Tier
            med_ts = (
                ind_raw.groupby(["report_date", "asset_tier"], as_index=False)
                .median(numeric_only=True)
            )
            sum_ts = (
                ind_raw.groupby(["report_date", "asset_tier"], as_index=False)[
                    ["unrl_gl_b", "ndfi_exp_b", "brokered_b"]
                ]
                .sum()
            )

            # Row 1: Earnings & Margin Cycle + Credit Cycle
            it1, it2 = st.columns(2)
            with it1:
                earn_metric = st.selectbox(
                    "Earnings & Margin Metric (Peer Median)",
                    ["NIM (%)", "Cost of Deposits (%)", "ROA (%)", "ROTCE (%)", "PPNR / Assets (%)"],
                    key="t1a_earn_m",
                )
                earn_col_map = {
                    "NIM (%)": "nim_pct",
                    "Cost of Deposits (%)": "cod_pct",
                    "ROA (%)": "roa_pct",
                    "ROTCE (%)": "rotce_pct",
                    "PPNR / Assets (%)": "ppnr_pct",
                }
                fig_ind_earn = px.line(
                    med_ts,
                    x="report_date",
                    y=earn_col_map[earn_metric],
                    color="asset_tier",
                    category_orders={"asset_tier": tier_order},
                    markers=True,
                    color_discrete_sequence=PASTEL_PRIMARY_PALETTE,
                    title=f"Peer-Tier Median {earn_metric}",
                    labels={"report_date": "Quarter", earn_col_map[earn_metric]: earn_metric, "asset_tier": "Asset Tier"},
                )
                fig_ind_earn.update_traces(line=dict(width=3), marker=dict(size=7))
                st.plotly_chart(style_sla_chart(fig_ind_earn), use_container_width=True)

            with it2:
                cred_metric = st.selectbox(
                    "Credit & Concentration Metric (Peer Median)",
                    ["Noncurrent / Assets (%)", "Annualized Net Charge-Offs (%)", "CRE / (Tier 1 + ACL) (%)"],
                    key="t1a_cred_m",
                )
                cred_col_map = {
                    "Noncurrent / Assets (%)": "npa_pct",
                    "Annualized Net Charge-Offs (%)": "nco_pct",
                    "CRE / (Tier 1 + ACL) (%)": "cre_pct",
                }
                fig_ind_cred = px.line(
                    med_ts,
                    x="report_date",
                    y=cred_col_map[cred_metric],
                    color="asset_tier",
                    category_orders={"asset_tier": tier_order},
                    markers=True,
                    color_discrete_sequence=PASTEL_PRIMARY_PALETTE,
                    title=f"Peer-Tier Median {cred_metric}",
                    labels={"report_date": "Quarter", cred_col_map[cred_metric]: cred_metric, "asset_tier": "Asset Tier"},
                )
                fig_ind_cred.update_traces(line=dict(width=3), marker=dict(size=7))
                st.plotly_chart(style_sla_chart(fig_ind_cred), use_container_width=True)

            # Row 2: Funding & Liquidity Pressure + System Risk Pools ($B)
            it3, it4 = st.columns(2)
            with it3:
                fund_metric = st.selectbox(
                    "Funding & Deposit Metric (Peer Median)",
                    ["Loans-to-Deposits (%)", "Uninsured Deposits (%)", "Non-Interest-Bearing (NIB) (%)"],
                    key="t1a_fund_m",
                )
                fund_col_map = {
                    "Loans-to-Deposits (%)": "ltd_pct",
                    "Uninsured Deposits (%)": "uninsured_pct",
                    "Non-Interest-Bearing (NIB) (%)": "nib_pct",
                }
                fig_ind_fund = px.line(
                    med_ts,
                    x="report_date",
                    y=fund_col_map[fund_metric],
                    color="asset_tier",
                    category_orders={"asset_tier": tier_order},
                    markers=True,
                    color_discrete_sequence=PASTEL_PRIMARY_PALETTE,
                    title=f"Peer-Tier Median {fund_metric}",
                    labels={"report_date": "Quarter", fund_col_map[fund_metric]: fund_metric, "asset_tier": "Asset Tier"},
                )
                fig_ind_fund.update_traces(line=dict(width=3), marker=dict(size=7))
                st.plotly_chart(style_sla_chart(fig_ind_fund), use_container_width=True)

            with it4:
                pool_metric = st.selectbox(
                    "Aggregate System Risk Pool ($ Billions, Stacked by Tier)",
                    [
                        "Unrealized AFS + HTM G/L ($B)",
                        "Total NDFI Exposure — Funded + Unused ($B)",
                        "Brokered Deposits ($B)",
                    ],
                    key="t1a_pool_m",
                )
                pool_col_map = {
                    "Unrealized AFS + HTM G/L ($B)": "unrl_gl_b",
                    "Total NDFI Exposure — Funded + Unused ($B)": "ndfi_exp_b",
                    "Brokered Deposits ($B)": "brokered_b",
                }
                fig_ind_pool = px.bar(
                    sum_ts,
                    x="report_date",
                    y=pool_col_map[pool_metric],
                    color="asset_tier",
                    category_orders={"asset_tier": tier_order},
                    color_discrete_sequence=PASTEL_PRIMARY_PALETTE,
                    title=f"System-Wide {pool_metric}",
                    labels={"report_date": "Quarter", pool_col_map[pool_metric]: "$ Billions", "asset_tier": "Asset Tier"},
                )
                fig_ind_pool.update_layout(barmode="relative")
                st.plotly_chart(style_sla_chart(fig_ind_pool), use_container_width=True)

        # ---- Dedicated Glossary for Sub-Tab 1A ----
        with st.expander("📖 Industry & Peer-Tier Trends Glossary (Wall Street Macro Framework)", expanded=False):
            st.markdown("""
#### Why Segment by Asset Tier & Use Peer Medians?
Institutional bank research desks (KBW, Piper Sandler, Goldman Sachs) and the **FDIC Quarterly Banking Profile (QBP)** separate the U.S. banking system into three structural tiers because the ~35 banks above `$100B` hold over 70% of industry assets and would otherwise distort industry-wide averages:
* **Large / G-SIB (`>$100B`):** Diversified fee income, capital-markets/trading desks, international offices, and Category I–IV stress-test/AOCI rules.
* **Regional (`$10B–$100B`):** Spread-dependent commercial & CRE lenders competing directly with money-market funds for commercial deposits.
* **Community (`<$10B`):** Relationship-driven local lenders funded primarily by sticky core retail deposits; often elect the simplified CBLR capital framework.

We plot **peer medians** for ratios (eliminating distortion from single failing banks or specialty credit-card monolines) and **stacked dollar totals ($B)** for systemic risk pools so you can see where aggregate dollar risk sits.

---

#### Macro Trend Metrics & What Divergence Signals
| Category | Metrics Tracked | Analytical Signal to Watch |
| :--- | :--- | :--- |
| **Earnings & Margin Cycle** | **NIM (%)**, **Cost of Deposits (%)**, **ROA (%)**, **ROTCE (%)**, **PPNR / Assets (%)** | Comparing **NIM** and **Cost of Deposits** across tiers reveals the **deposit-beta battle**—when regional Cost of Deposits rises faster than G-SIBs, regional NIM compresses first. **PPNR / Assets** shows core earning power before CECL provisions. |
| **Credit & Concentration Cycle** | **Noncurrent / Assets (%)**, **Annualized Net Charge-Offs (%)**, **CRE / (Tier 1 + ACL) (%)** | Tracks where credit losses surface first in a downturn (e.g., consumer/credit-card NCOs often spike first at `>$100B` banks, while commercial real estate NPAs concentrate in `$10B–$100B` regionals). |
| **Funding & Deposit Franchise** | **Loans-to-Deposits (%)**, **Uninsured Deposits (%)**, **NIB Deposits (%)** | Falling **NIB (%)** (0%-cost checking accounts migrating into high-yield CDs) alongside rising **Loans-to-Deposits** signals tightening system liquidity and future margin pressure. |
| **System Risk Pools ($B)** | **Unrealized AFS+HTM G/L ($B)**, **Total NDFI Exposure ($B)**, **Brokered Deposits ($B)** | Measures aggregate dollar overhang across the banking system: rate-driven bond duration losses, shadow-bank/private-credit exposure (`PV05`–`PV16`), and wholesale funding reliance. |
""")

    # ------------------------------------------
    # SUB-TAB 1B: TROUBLED-BANK SCREENER (GROUPED HEADERS)
    # ------------------------------------------
    with sub_scr:
        col_f1, col_f2, col_f3, col_f4, col_f5, col_f6 = st.columns(6)
        with col_f1:
            selected_q = st.selectbox("Reporting Quarter", quarters, index=0, key="t1_q")
        with col_f2:
            selected_tier = st.selectbox(
                "Asset Tier",
                [
                    "All Tiers",
                    "Large / G-SIB (>$100B)",
                    "Regional ($10B-$100B)",
                    "Community (<$10B)",
                ],
                index=0,
                key="t1_tier",
            )
        with col_f3:
            min_assets_m = st.number_input(
                "Min Total Assets ($M)", min_value=0, value=100, step=50, key="t1_min_a"
            )
        with col_f4:
            min_camels_z = st.slider(
                "Min Composite CAMELS Z-Score",
                min_value=-1.0,
                max_value=4.0,
                value=1.0,
                step=0.25,
                key="t1_camels",
            )
        with col_f5:
            min_hist_npl_z = st.slider(
                "Min 12Q Rolling NPL Z-Score",
                min_value=-1.0,
                max_value=5.0,
                value=0.0,
                step=0.25,
                key="t1_npl",
            )
        with col_f6:
            sort_choice = st.selectbox(
                "Rank Watchlist By",
                [
                    "Composite CAMELS Z (High)",
                    "SCOR Proxy (High)",
                    "Adjusted TCE (%) (Low)",
                    "Liq / Uninsured (%) (Low)",
                    "Texas Ratio (%) (High)",
                    "Tier 1 Leverage (%) (Low)",
                    "CRE / Cap (%) (High)",
                    "Unrealized G/L / CET1 (Worst)",
                    "NIM 4Q Chg (bps) (Worst)",
                ],
                index=0,
                key="t1_sort",
            )

        unrl_sql = safe_col_sql(
            avail_cols,
            "unrealized_gl_to_cet1",
            "ROUND(m.unrealized_gl_to_cet1 * 100, 1)",
            "ROUND(((m.afs_unrealized_gl + m.htm_unrealized_gl) / NULLIF(COALESCE(NULLIF(m.cet1_capital, 0), m.tier1_capital), 0)) * 100, 1)",
        )
        adj_tce_sql = safe_col_sql(
            avail_cols,
            "adj_tce_ratio",
            "ROUND(m.adj_tce_ratio * 100, 2)",
            "ROUND(((m.tangible_equity + m.total_unrealized_gl) / NULLIF(m.total_assets - m.intangible_assets, 0)) * 100, 2)",
        )
        liq_unins_sql = safe_col_sql(
            avail_cols,
            "liq_to_uninsured",
            "ROUND(m.liq_to_uninsured * 100, 0)",
            "ROUND((m.liquid_assets / NULLIF(m.uninsured_deposits, 0)) * 100, 0)",
        )
        nim_4q_sql = safe_col_sql(
            avail_cols,
            "nim_change_4q_bps",
            "ROUND(m.nim_change_4q_bps, 0)",
            "NULL",
        )
        scor_sql = safe_col_sql(
            avail_cols, "scor_proxy_score", "ROUND(m.scor_proxy_score, 1)", "NULL"
        )
        camels_n_sql = safe_col_sql(
            avail_cols, "camels_z_components", "m.camels_z_components", "NULL"
        )

        order_map = {
            "Composite CAMELS Z (High)": "m.composite_camels_z DESC",
            "SCOR Proxy (High)": (
                "m.scor_proxy_score DESC"
                if "scor_proxy_score" in avail_cols
                else "m.composite_camels_z DESC"
            ),
            "Adjusted TCE (%) (Low)": (
                "m.adj_tce_ratio ASC"
                if "adj_tce_ratio" in avail_cols
                else "((m.tangible_equity + m.total_unrealized_gl) / NULLIF(m.total_assets - m.intangible_assets, 0)) ASC"
            ),
            "Liq / Uninsured (%) (Low)": (
                "m.liq_to_uninsured ASC"
                if "liq_to_uninsured" in avail_cols
                else "(m.liquid_assets / NULLIF(m.uninsured_deposits, 0)) ASC"
            ),
            "Texas Ratio (%) (High)": "m.texas_ratio DESC",
            "Tier 1 Leverage (%) (Low)": "m.tier1_leverage_ratio ASC",
            "CRE / Cap (%) (High)": "m.cre_to_tier1_plus_acl DESC",
            "Unrealized G/L / CET1 (Worst)": (
                "m.unrealized_gl_to_cet1 ASC"
                if "unrealized_gl_to_cet1" in avail_cols
                else "m.composite_camels_z DESC"
            ),
            "NIM 4Q Chg (bps) (Worst)": (
                "m.nim_change_4q_bps ASC"
                if "nim_change_4q_bps" in avail_cols
                else "m.composite_camels_z DESC"
            ),
        }
        order_clause = order_map[sort_choice]

        tier_clause = ""
        t1_params = [selected_q, min_assets_m, min_camels_z, min_hist_npl_z]
        if selected_tier != "All Tiers" and "asset_tier" in avail_cols:
            tier_clause = "AND m.asset_tier = ?"
            t1_params.append(selected_tier)

        sql = f"""
            SELECT b.cert_number AS "FDIC Cert",
                   b.bank_name AS "Bank Name",
                   b.state AS "State",
                   ROUND(m.total_assets / 1000.0, 1) AS "Assets ($M)",
                   ROUND(m.texas_ratio * 100, 1) AS "Texas Ratio (%)",
                   ROUND(m.tier1_leverage_ratio * 100, 2) AS "Tier 1 Lev (%)",
                   ROUND(m.npa_to_assets * 100, 2) AS "Noncurr / Assets (%)",
                   ROUND(m.cre_to_tier1_plus_acl * 100, 0) AS "CRE / Cap (%)",
                   {unrl_sql} AS "Unrl G/L / CET1 (%)",
                   {adj_tce_sql} AS "Adj. TCE (%)",
                   {liq_unins_sql} AS "Liq / Unins (%)",
                   ROUND(m.loans_to_deposits * 100, 1) AS "Loans / Dep (%)",
                   ROUND(m.uninsured_ratio * 100, 1) AS "Uninsured (%)",
                   {nim_4q_sql} AS "NIM 4Q Chg (bps)",
                   {scor_sql} AS "SCOR Proxy",
                   ROUND(m.composite_camels_z, 2) AS "CAMELS Z",
                   {camels_n_sql} AS "CAMELS N"
            FROM quarterly_metrics m
            JOIN banks b ON m.rssd_id = b.rssd_id
            WHERE m.report_date = ?
              AND (m.total_assets / 1000.0) >= ?
              AND COALESCE(m.composite_camels_z, -99) >= ?
              AND COALESCE(m.z_hist_npl, -99) >= ?
              {tier_clause}
            ORDER BY {order_clause}
            LIMIT 250
        """
        watchlist_df = run_query(sql, tuple(t1_params))

        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Flagged Institutions", f"{len(watchlist_df):,}")
        if not watchlist_df.empty:
            m2.metric(
                "Combined Flagged Assets",
                f"${watchlist_df['Assets ($M)'].sum() / 1000:,.1f} B",
            )
            m3.metric(
                "Median Texas Ratio", f"{watchlist_df['Texas Ratio (%)'].median():.1f}%"
            )
            m4.metric(
                "Median Tier 1 Leverage",
                f"{watchlist_df['Tier 1 Lev (%)'].median():.2f}%",
            )
            m5.metric(
                "Median Adj. TCE",
                f"{watchlist_df['Adj. TCE (%)'].median():.2f}%",
            )

        # Apply Grouped MultiIndex Column Headers
        grouped_cols = pd.MultiIndex.from_tuples([
            ("Institution", "FDIC Cert"),
            ("Institution", "Bank Name"),
            ("Institution", "State"),
            ("Institution", "Assets ($M)"),
            ("5 Core Regulatory Indicators", "Texas Ratio (%)"),
            ("5 Core Regulatory Indicators", "Tier 1 Lev (%)"),
            ("5 Core Regulatory Indicators", "Noncurr / Assets (%)"),
            ("5 Core Regulatory Indicators", "CRE / Cap (%)"),
            ("5 Core Regulatory Indicators", "Unrl G/L / CET1 (%)"),
            ("Private-Analyst Stress Proxies", "Adj. TCE (%)"),
            ("Private-Analyst Stress Proxies", "Liq / Unins (%)"),
            ("Private-Analyst Stress Proxies", "Loans / Dep (%)"),
            ("Private-Analyst Stress Proxies", "Uninsured (%)"),
            ("Private-Analyst Stress Proxies", "NIM 4Q Chg (bps)"),
            ("Distress Scores", "SCOR Proxy"),
            ("Distress Scores", "CAMELS Z"),
            ("Distress Scores", "CAMELS N"),
        ])
        display_wl = watchlist_df.copy()
        display_wl.columns = grouped_cols

        def style_threshold_cells(df):
            NORMAL = (
                "background-color: #F4F7FA; color: #1A1A1A; font-family: 'Inter',"
                " sans-serif; font-weight: 600;"
            )
            SEVERE = (
                "background-color: #FEE2E2; color: #B91C1C; font-family: 'Inter',"
                " sans-serif; font-weight: 700;"
            )
            MODERATE = (
                "background-color: #FEF3C7; color: #C2410C; font-family: 'Inter',"
                " sans-serif; font-weight: 700;"
            )
            CRITICAL = (
                "background-color: #991B1B; color: #FFFFFF; font-family: 'Inter',"
                " sans-serif; font-weight: 700;"
            )

            styles = pd.DataFrame(NORMAL, index=df.index, columns=df.columns)

            # 5 Core Regulatory Indicators
            c = ("5 Core Regulatory Indicators", "Texas Ratio (%)")
            v = pd.to_numeric(df[c], errors="coerce")
            styles.loc[v > 50.0, c] = MODERATE
            styles.loc[v > 100.0, c] = SEVERE

            c = ("5 Core Regulatory Indicators", "Tier 1 Lev (%)")
            v = pd.to_numeric(df[c], errors="coerce")
            styles.loc[v < 5.0, c] = MODERATE
            styles.loc[v < 4.0, c] = SEVERE
            styles.loc[v <= 2.0, c] = CRITICAL

            c = ("5 Core Regulatory Indicators", "Noncurr / Assets (%)")
            v = pd.to_numeric(df[c], errors="coerce")
            styles.loc[v > 2.0, c] = MODERATE
            styles.loc[v > 5.0, c] = SEVERE

            c = ("5 Core Regulatory Indicators", "CRE / Cap (%)")
            v = pd.to_numeric(df[c], errors="coerce")
            styles.loc[v > 300.0, c] = SEVERE

            c = ("5 Core Regulatory Indicators", "Unrl G/L / CET1 (%)")
            v = pd.to_numeric(df[c], errors="coerce")
            styles.loc[v < -25.0, c] = MODERATE
            styles.loc[v < -50.0, c] = SEVERE

            # Private-Analyst Stress Proxies (Bauer / Weiss / Veribanc Style)
            c = ("Private-Analyst Stress Proxies", "Adj. TCE (%)")
            v = pd.to_numeric(df[c], errors="coerce")
            styles.loc[v < 7.0, c] = MODERATE
            styles.loc[v < 5.0, c] = SEVERE
            styles.loc[v <= 0.0, c] = CRITICAL

            c = ("Private-Analyst Stress Proxies", "Liq / Unins (%)")
            v = pd.to_numeric(df[c], errors="coerce")
            styles.loc[v < 100.0, c] = MODERATE
            styles.loc[v < 50.0, c] = SEVERE

            c = ("Private-Analyst Stress Proxies", "Loans / Dep (%)")
            v = pd.to_numeric(df[c], errors="coerce")
            styles.loc[v > 90.0, c] = MODERATE
            styles.loc[v > 100.0, c] = SEVERE

            c = ("Private-Analyst Stress Proxies", "Uninsured (%)")
            v = pd.to_numeric(df[c], errors="coerce")
            styles.loc[v > 40.0, c] = MODERATE
            styles.loc[v > 50.0, c] = SEVERE

            c = ("Private-Analyst Stress Proxies", "NIM 4Q Chg (bps)")
            v = pd.to_numeric(df[c], errors="coerce")
            styles.loc[v < -25.0, c] = MODERATE
            styles.loc[v < -50.0, c] = SEVERE

            # Distress Scores
            c = ("Distress Scores", "SCOR Proxy")
            v = pd.to_numeric(df[c], errors="coerce")
            styles.loc[v >= 50.0, c] = MODERATE
            styles.loc[v >= 75.0, c] = SEVERE

            c = ("Distress Scores", "CAMELS Z")
            v = pd.to_numeric(df[c], errors="coerce")
            styles.loc[v > 1.50, c] = MODERATE
            styles.loc[v > 2.00, c] = SEVERE

            c = ("Distress Scores", "CAMELS N")
            v = pd.to_numeric(df[c], errors="coerce")
            styles.loc[v < 6, c] = MODERATE
            styles.loc[v < 4, c] = SEVERE

            return styles

        styled_watchlist = display_wl.style.apply(
            style_threshold_cells, axis=None
        ).format(
            {
                ("Institution", "Assets ($M)"): "{:,.1f}",
                ("5 Core Regulatory Indicators", "Texas Ratio (%)"): "{:.1f}",
                ("5 Core Regulatory Indicators", "Tier 1 Lev (%)"): "{:.2f}",
                ("5 Core Regulatory Indicators", "Noncurr / Assets (%)"): "{:.2f}",
                ("5 Core Regulatory Indicators", "CRE / Cap (%)"): "{:.0f}",
                ("5 Core Regulatory Indicators", "Unrl G/L / CET1 (%)"): "{:.1f}",
                ("Private-Analyst Stress Proxies", "Adj. TCE (%)"): "{:.2f}",
                ("Private-Analyst Stress Proxies", "Liq / Unins (%)"): "{:.0f}",
                ("Private-Analyst Stress Proxies", "Loans / Dep (%)"): "{:.1f}",
                ("Private-Analyst Stress Proxies", "Uninsured (%)"): "{:.1f}",
                ("Private-Analyst Stress Proxies", "NIM 4Q Chg (bps)"): "{:+.0f}",
                ("Distress Scores", "SCOR Proxy"): "{:.1f}",
                ("Distress Scores", "CAMELS Z"): "{:.2f}",
                ("Distress Scores", "CAMELS N"): "{:.0f}/6",
            },
            na_rep="—",
        )

        st.dataframe(styled_watchlist, use_container_width=True, hide_index=True)

        if not watchlist_df.empty:
            st.download_button(
                label="Download Troubled-Bank Watchlist (CSV)",
                data=watchlist_df.to_csv(index=False).encode("utf-8"),
                file_name=f"troubled_bank_watchlist_{selected_q}.csv",
                mime="text/csv",
            )

# ---- Dedicated Enhanced Glossary for Sub-Tab 1B ----
        with st.expander(
            "📖 Troubled-Bank Screener Glossary: Regulatory Indicators, Private-Analyst Stress Proxies & Distress Scores",
            expanded=False,
        ):
            st.markdown(
                f"### {ICON_GEAR}Group 1: The 5 Core Regulatory Troubled-Bank Indicators",
                unsafe_allow_html=True,
            )
            st.markdown("""
1. **Texas Ratio (%):** `(Nonaccrual Loans + 90+ DPD + OREO) / (Tangible Equity + ACL)`. *Thresholds:* **> 50%** Watch; **> 100%** Severe failure risk (bad assets exceed the entire tangible capital and reserve cushion).
2. **Tier 1 Leverage Ratio (%):** `Tier 1 Capital / Average Total Assets` (Schedule RC-R `7204`). *PCA Statutory Thresholds:* **< 5.0%** below Well-Capitalized; **< 4.0%** Undercapitalized; **≤ 2.0%** Critically Undercapitalized (mandatory FDIC receivership within 90 days).
3. **Noncurrent Assets / Total Assets (%):** `(Nonaccrual Loans + 90+ DPD + OREO) / Total Assets`. *Thresholds:* **> 2.0%** Watch; **> 5.0%** Severe asset-quality deterioration.
4. **CRE / Cap (%):** `Total CRE Loans / (Tier 1 Capital + ACL)`. *Interagency FIL-104-2006 Guidance:* **> 300%** (especially when paired with ≥ 50% 3-year CRE growth) triggers heightened supervisory scrutiny.
5. **Unrl G/L / CET1 (%):** `(AFS Unrealized G/L + HTM Unrealized G/L) / CET1 Capital` (pre-tax; negative = paper loss). *Thresholds:* **< -25%** Watch; **< -50%** Severe capital drag; **< -100%** losses exceed CET1 buffer.
""")

            st.divider()

            st.markdown(
                f"### {ICON_PULSE}Group 2: Private-Analyst Stress Proxies *(BauerFinancial / Weiss / Veribanc Style)*",
                unsafe_allow_html=True,
            )
            st.markdown("""
Developed and popularized after the 2023 regional-bank failures to capture **mark-to-market insolvency, bank-run liquidity, and margin compression** using public Call Report filings:

* **Adj. TCE (%) — *Adjusted Capital Stress Test*:** `(Tangible Equity + AFS & HTM Unrealized G/L) / Tangible Assets`. Strips out goodwill and deducts unrealized bond losses to test real mark-to-market solvency. *Thresholds:* **< 7.0%** Watch; **< 5.0%** Severe; **≤ 0.0%** Critical (mark-to-market insolvent if forced to sell securities). *Note:* For Category I/II G-SIBs, AFS losses are already reflected in equity, so this ratio is slightly conservative on AFS while capturing HTM.
* **Liq / Unins (%) — *Bank-Run Liquidity Coverage*:** `Liquid Assets (Cash + Securities) / Uninsured Deposits`. Public Call Report proxy for immediate run coverage (since unused FHLB and Fed Discount Window borrowing lines are not disclosed in public Call Reports). *Thresholds:* **< 100%** Watch (cannot cover a full uninsured run from on-balance-sheet liquidity alone); **< 50%** Severe.
* **Loans / Dep (%) — *Funding Stretch*:** `Total Loans / Total Deposits`. *Thresholds:* **> 90%** Watch; **> 100%** Severe (heavily loaned-up and reliant on wholesale/FHLB funding).
* **Uninsured (%) — *Depositor Flight Risk*:** `Uninsured Deposits / Total Deposits` (Schedule RC-O `RCON5597` for ≥ $1B; FDIC estimate for < $1B). *Thresholds:* **> 40%** Watch; **> 50%** High run risk.
* **NIM 4Q Chg (bps) — *Margin Compression Test*:** Current quarter's annualized NIM minus the same quarter one year prior, in basis points. *Thresholds:* **< -25 bps** Watch; **< -50 bps** Severe margin compression (deposit costs rising faster than asset yields, threatening organic loss-absorption capacity).
""")

            st.divider()

            st.markdown(
                f"### {ICON_LAYERS}Group 3: Composite Distress Scores *(Asset-Tier Peer-Grouped)*",
                unsafe_allow_html=True,
            )
            st.markdown("""
* **SCOR Proxy (`0–100`):** 12-factor quarterly downgrade risk index modeled on the FDIC's Statistical CAMELS Off-Site Rating (SCOR) inputs, scored within each bank's asset tier. *Thresholds:* **≥ 50.0** Watch; **≥ 75.0** High 1-year downgrade risk.
* **CAMELS Z & CAMELS N (`X/6`):** Equal-weighted peer-tier Z-score across Capital (-), NPA (+), Texas Ratio (+), ROA (-), Liquidity (-), and Uninsured Deposits (+). *Thresholds:* **> +1.50** Watch; **> +2.00** Severe. **`CAMELS N`** flags when fewer than 6 components are reported (e.g., CBLR banks without CET1).
""")

# ==========================================
# TAB 2: SINGLE-BANK 12Q HISTORICAL TRAJECTORY
# ==========================================
with tab2:
    st.markdown(
        f'<div class="sla-section-title">{ICON_GEAR}Single-Bank 12-Quarter'
        " Troubled-Bank Surveillance &amp; Risk Portfolios</div>",
        unsafe_allow_html=True,
    )

    banks_list = run_query(
        "SELECT rssd_id, parent_rssd_id, bank_name, street_address, state,"
        " zip_code, cert_number, bank_name || ' (' || state || ' - Cert #' ||"
        " COALESCE(CAST(CAST(cert_number AS INTEGER) AS TEXT), 'N/A') || ')' AS"
        " label FROM banks ORDER BY bank_name"
    )
    labels = banks_list["label"].tolist()

    default_idx = 0
    if (
        "selected_bank_label" in st.session_state
        and st.session_state["selected_bank_label"] in labels
    ):
        default_idx = labels.index(st.session_state["selected_bank_label"])

    selected_label = st.selectbox(
        "Search & Select Bank", labels, index=default_idx
    )

    show_notes = st.toggle(
        "Show 'What This Unlocks' Chart Insights", value=True, key="t2_show_notes"
    )

    CHART_NOTES = {
        # Overview & 5-Gate Scorecard
        "overview_5gate": "Flags simultaneous multi-pillar breakdown—especially when Unrealized Losses (< -25%) converge with high Uninsured Deposits (> 40%).",
        "overview_bs": "Separates organic balance-sheet expansion from defensive shrinking or deposit outflows forcing wholesale borrowing.",

        # C — Capital Adequacy
        "cap_stack": "Reveals Tier 2 debt reliance (Total RBC vs. CET1), mark-to-market AOCI/HTM erosion (Reported vs. Adjusted CET1), and headroom above the 4% PCA leverage floor.",
        "scor_proxy": "Signals rising probability of a confidential CAMELS downgrade to 3–5 well ahead of on-site exam cycles (≥ 50 Watch, ≥ 75 High Risk).",
        "camels_z": "Measures multi-pillar peer divergence within the bank's asset tier (> +1.50 flags a statistical distress outlier).",
        "bank_z": "Quantifies distance to default—how many standard deviations of earnings volatility would wipe out the equity buffer (< 10 signals thin resilience).",
        "altman_z": "Tracks directional insolvency pressure across liquidity, retained earnings, operating income, and leverage (focus on the slope rather than the 2.60 corporate cutoff).",

        # A — Asset Quality & CRE
        "cre_cd": "Distinguishes speculative construction risk (C&D ≥ 100%) from stabilized commercial property concentration (Total CRE ≥ 300%).",
        "npa_nco": "Exposes the lag between delinquency and loss recognition—rising NPAs with flat charge-offs can signal delayed write-downs.",
        "texas_ratio": "Tests whether bad assets are outpacing tangible capital plus reserves (> 50% Watch, > 100% severe solvency strain).",
        "acl_npl": "Shows reserve adequacy per dollar of nonperforming loans—falling coverage during rising NPAs signals under-reserving to protect earnings.",
        "cre_growth_3y": "Captures rapid CRE buildup—pairing ≥ 50% 3-year growth with ≥ 300% CRE triggers heightened interagency supervisory scrutiny.",
        "npl_z": "Detects sudden credit inflection points against the bank's own 3-year baseline (> +2.0 SD flags an abnormal break even at low absolute levels).",
        "ndfi_vol": "Surfaces off-balance-sheet draw risk—large Unused Commitments can convert into sudden liquidity drains during market stress.",
        "ndfi_cap": "Measures shadow-bank capital concentration on the same loss-absorbing basis as CRE (> 100% of Tier 1 + ACL draws supervisory scrutiny).",
        "ndfi_mix": "Pinpoints which non-bank sub-sector (Mortgage, Business, PE, Consumer, Other) drives indirect credit and liquidity exposure.",

        # E — Earnings & Efficiency
        "ppnr_roa": "The spread between PPNR and ROA isolates credit provisions and taxes—separating a temporary reserve shock from a core revenue collapse.",
        "nim_cod": "Visualizes real-time deposit beta—showing how rapidly rising deposit costs are compressing net interest margin.",
        "rotce": "Core Wall Street franchise test—shows whether the bank earns above its ~8% cost of equity on tangible capital (≥ 12% strong franchise).",
        "efficiency": "Measures operating discipline—how many cents of overhead it costs to generate $1 of revenue (< 65% strong, > 80% bloated or revenue-starved).",
        "fee_inc": "Shows revenue diversification—higher fee income cushions earnings when rate cycles squeeze lending spreads.",
        "op_lev": "Quantitative proxy for Management ('M')—positive values confirm revenue is growing faster than operating expenses.",

        # L — Liquidity & Funding
        "dep_franchise": "Distinguishes sticky 0%-cost operating accounts (NIB) from runnable uninsured balances and rate-sensitive brokered hot money.",
        "liq_fhlb": "Reveals whether the liquidity cushion is organic or propped up by collateralized FHLB borrowing (> 15% FHLB signals strain).",
        "unins_vs_liq": "Direct run-survival check—if Uninsured Deposits sit far above Liquid Assets, a rapid outflow requires emergency FHLB or Fed borrowing.",
        "ltd": "Gauges balance-sheet stretch—ratios above 90%–100% indicate the bank is 'loaned up' and reliant on non-deposit funding.",
        "unins_z": "Flags statistically abnormal uninsured deposit flight (< -2.0 SD) or hot-money inflows (> +2.0 SD) against the bank's 3-year norm.",
        "repos": "Spots urgent short-term wholesale cash needs at regional/community banks (note: large repo books at G-SIBs reflect normal market-making).",

        # S — Sensitivity to Market Risk
        "unrl_dollars": "Separates AFS losses (mark-to-market) from HTM losses (locked on the balance sheet unless tainted) in raw dollar terms.",
        "unrl_cet1": "Measures pre-tax capital drag if securities had to be liquidated (< -25% Watch, < -50% Severe; typically an earnings drag if funding is sticky).",
        "res_duration": "Tracks combined long-duration housing exposure (> 25% creates negative convexity / extension risk when higher rates halt refinancing).",
    }

    st.session_state["selected_bank_label"] = selected_label

    bank_meta = banks_list.loc[banks_list["label"] == selected_label].iloc[0]
    selected_rssd = int(bank_meta["rssd_id"])
    parent_rssd = (
        int(bank_meta["parent_rssd_id"])
        if pd.notna(bank_meta["parent_rssd_id"])
        and bank_meta["parent_rssd_id"] > 0
        else None
    )

    unrl_cet1_expr = safe_col_sql(
        avail_cols,
        "unrealized_gl_to_cet1",
        "unrealized_gl_to_cet1 * 100",
        "((afs_unrealized_gl + htm_unrealized_gl) / NULLIF(COALESCE(NULLIF(cet1_capital, 0), tier1_capital), 0)) * 100",
    )
    adj_cet1_expr = safe_col_sql(
        avail_cols, "adj_cet1_ratio", "adj_cet1_ratio * 100", "NULL"
    )
    fhlb_pct_expr = safe_col_sql(
        avail_cols, "fhlb_to_assets", "fhlb_to_assets * 100", "NULL"
    )
    repos_m_expr = safe_col_sql(
        avail_cols, "repos", "repos / 1000.0", "NULL"
    )
    rev_repos_m_expr = safe_col_sql(
        avail_cols, "reverse_repos", "reverse_repos / 1000.0", "NULL"
    )
    cre_3yr_expr = safe_col_sql(
        avail_cols, "cre_growth_3yr", "cre_growth_3yr * 100", "NULL"
    )
    scor_expr = safe_col_sql(
        avail_cols, "scor_proxy_score", "scor_proxy_score", "NULL"
    )
    total_rbc_expr = safe_col_sql(
        avail_cols, "total_rbc_ratio", "total_rbc_ratio * 100", "NULL"
    )
    cd_cap_expr = safe_col_sql(
        avail_cols, "cd_to_tier1_plus_acl", "cd_to_tier1_plus_acl * 100", "NULL"
    )
    nco_expr = safe_col_sql(
        avail_cols, "nco_rate", "nco_rate * 100", "NULL"
    )
    eff_expr = safe_col_sql(
        avail_cols, "efficiency_ratio", "efficiency_ratio * 100", "NULL"
    )
    cod_expr = safe_col_sql(
        avail_cols, "cost_of_deposits", "cost_of_deposits * 100", "NULL"
    )
    liq_ratio_expr = safe_col_sql(
        avail_cols, "liquid_assets_ratio", "liquid_assets_ratio * 100", "NULL"
    )
    ndfi_eq_expr = safe_col_sql(
        avail_cols, "ndfi_to_equity", "ndfi_to_equity * 100", "NULL"
    )
    ndfi_unused_expr = safe_col_sql(
        avail_cols, "ndfi_unused_commitments", "ndfi_unused_commitments / 1000.0", "NULL"
    )
    ndfi_tot_exp_expr = safe_col_sql(
        avail_cols, "ndfi_total_exp_to_cap", "ndfi_total_exp_to_cap * 100", "NULL"
    )
    ndfi_mort_expr = safe_col_sql(
        avail_cols, "ndfi_mortgage", "ndfi_mortgage / 1000.0", "NULL"
    )
    ndfi_biz_expr = safe_col_sql(
        avail_cols, "ndfi_business", "ndfi_business / 1000.0", "NULL"
    )
    ndfi_pe_expr = safe_col_sql(
        avail_cols, "ndfi_pe", "ndfi_pe / 1000.0", "NULL"
    )
    ndfi_cons_expr = safe_col_sql(
        avail_cols, "ndfi_consumer", "ndfi_consumer / 1000.0", "NULL"
    )
    ndfi_oth_expr = safe_col_sql(
        avail_cols, "ndfi_other", "ndfi_other / 1000.0", "NULL"
    )
    ndfi_u_mort_expr = safe_col_sql(
        avail_cols, "ndfi_unused_mortgage", "ndfi_unused_mortgage / 1000.0", "NULL"
    )
    ndfi_u_biz_expr = safe_col_sql(
        avail_cols, "ndfi_unused_business", "ndfi_unused_business / 1000.0", "NULL"
    )
    ndfi_u_pe_expr = safe_col_sql(
        avail_cols, "ndfi_unused_pe", "ndfi_unused_pe / 1000.0", "NULL"
    )
    ndfi_u_cons_expr = safe_col_sql(
        avail_cols, "ndfi_unused_consumer", "ndfi_unused_consumer / 1000.0", "NULL"
    )
    ndfi_u_oth_expr = safe_col_sql(
        avail_cols, "ndfi_unused_other", "ndfi_unused_other / 1000.0", "NULL"
    )
    rotce_expr = safe_col_sql(avail_cols, "rotce", "rotce * 100", "NULL")
    ppnr_expr = safe_col_sql(avail_cols, "ppnr_to_assets", "ppnr_to_assets * 100", "NULL")
    fee_expr = safe_col_sql(avail_cols, "fee_income_ratio", "fee_income_ratio * 100", "NULL")
    oplev_expr = safe_col_sql(
        avail_cols, "operating_leverage_yoy", "operating_leverage_yoy * 100", "NULL"
    )
    nib_expr = safe_col_sql(avail_cols, "nib_to_deposits", "nib_to_deposits * 100", "NULL")

    hist = run_query(
        f"""
        SELECT report_date,
               total_assets / 1000.0 AS assets_m,
               total_liabilities / 1000.0 AS liabilities_m,
               total_equity / 1000.0 AS equity_m,
               total_deposits / 1000.0 AS deposits_m,
               roa * 100 AS roa_pct,
               nim * 100 AS nim_pct,
               {eff_expr} AS efficiency_pct,
               {cod_expr} AS cod_pct,
               {rotce_expr} AS rotce_pct,
               {ppnr_expr} AS ppnr_pct,
               {fee_expr} AS fee_inc_pct,
               {oplev_expr} AS op_lev_pct,
               {nib_expr} AS nib_pct,
               loans_to_deposits * 100 AS ltd_pct,
               composite_camels_z,
               {scor_expr} AS scor_proxy,
               z_hist_npl,
               z_hist_uninsured_qoq,
               cet1_ratio * 100 AS cet1_pct,
               {adj_cet1_expr} AS adj_cet1_pct,
               {total_rbc_expr} AS total_rbc_pct,
               tier1_leverage_ratio * 100 AS leverage_pct,
               texas_ratio * 100 AS texas_pct,
               npa_to_assets * 100 AS npa_pct,
               {nco_expr} AS nco_pct,
               acl_coverage_ratio * 100 AS acl_cov_pct,
               uninsured_ratio * 100 AS uninsured_pct,
               uninsured_deposits / 1000.0 AS uninsured_m,
               liquid_assets / 1000.0 AS liquid_m,
               {liq_ratio_expr} AS liquid_ratio_pct,
               brokered_ratio * 100 AS brokered_pct,
               {fhlb_pct_expr} AS fhlb_assets_pct,
               {repos_m_expr} AS repos_m,
               {rev_repos_m_expr} AS rev_repos_m,
               cre_to_tier1_plus_acl * 100 AS cre_pct,
               {cd_cap_expr} AS cd_pct,
               {cre_3yr_expr} AS cre_3yr_growth_pct,
               ndfi_loans / 1000.0 AS ndfi_m,
               {ndfi_unused_expr} AS ndfi_unused_m,
               {ndfi_eq_expr} AS ndfi_equity_pct,
               {ndfi_tot_exp_expr} AS ndfi_tot_exp_cap_pct,
               {ndfi_mort_expr} AS ndfi_mortgage_m,
               {ndfi_biz_expr} AS ndfi_business_m,
               {ndfi_pe_expr} AS ndfi_pe_m,
               {ndfi_cons_expr} AS ndfi_consumer_m,
               {ndfi_oth_expr} AS ndfi_other_m,
               {ndfi_u_mort_expr} AS ndfi_u_mortgage_m,
               {ndfi_u_biz_expr} AS ndfi_u_business_m,
               {ndfi_u_pe_expr} AS ndfi_u_pe_m,
               {ndfi_u_cons_expr} AS ndfi_u_consumer_m,
               {ndfi_u_oth_expr} AS ndfi_u_other_m,
               (ndfi_loans / NULLIF(tier1_capital + acl_loans, 0)) * 100 AS ndfi_cap_pct,
               afs_unrealized_gl / 1000.0 AS afs_gl_m,
               htm_unrealized_gl / 1000.0 AS htm_gl_m,
               {unrl_cet1_expr} AS unrl_gl_cet1_pct,
               (res_1_4_mortgages / NULLIF(total_assets, 0)) * 100 AS res_1_4_pct,
               (rmbs_securities / NULLIF(total_assets, 0)) * 100 AS rmbs_pct,
               bank_z_score,
               altman_z_prime
        FROM quarterly_metrics
        WHERE rssd_id = ?
        ORDER BY report_date ASC
        """,
        (selected_rssd,),
    )

    if not hist.empty:
        for col in hist.columns:
            if col != "report_date":
                hist[col] = pd.to_numeric(hist[col], errors="coerce").astype("float64")

        def plot_box(
            col_name, title, y_label, color_hex, thresholds=(), info_msg=None, note=None
        ):
            if col_name not in hist.columns or hist[col_name].dropna().empty:
                st.info(info_msg or f"**{title}:** Not reported or requires rebuilding `call_reports.db`.")
                return
            fig = px.line(
                hist,
                x="report_date",
                y=col_name,
                markers=True,
                color_discrete_sequence=[color_hex],
                title=title,
                labels={"report_date": "Quarter", col_name: y_label},
            )
            fig.update_traces(
                line=dict(width=3), marker=dict(size=7), showlegend=False
            )
            for t_val, t_lbl, t_dash, t_col in thresholds:
                fig.add_hline(
                    y=t_val,
                    line_dash=t_dash,
                    line_color=t_col,
                    annotation_text=t_lbl,
                    annotation_font_color=MIDNIGHT_NAVY,
                )
            st.plotly_chart(style_sla_chart(fig), use_container_width=True)
            if show_notes and note:
                st.caption(f"💡 {note}")

        def plot_multi_box(col_map, title, y_label, refs=None, note=None):
            valid = {
                k: v
                for k, v in col_map.items()
                if k in hist.columns and not hist[k].dropna().empty
            }
            if not valid:
                st.info(f"**{title}:** Not reported.")
                return
            df_m = hist[["report_date"] + list(valid.keys())].rename(columns=valid)
            fig = px.line(
                df_m,
                x="report_date",
                y=list(valid.values()),
                markers=True,
                color_discrete_sequence=PASTEL_PRIMARY_PALETTE,
                title=title,
                labels={"value": y_label, "report_date": "Quarter", "variable": "Metric"},
            )
            fig.update_traces(line=dict(width=3), marker=dict(size=7))
            if refs:
                for val, txt, dash, col in refs:
                    fig.add_hline(
                        y=val,
                        line_dash=dash,
                        line_color=col,
                        annotation_text=txt,
                        annotation_font_color=MIDNIGHT_NAVY,
                    )
            st.plotly_chart(style_sla_chart(fig), use_container_width=True)
            if show_notes and note:
                st.caption(f"💡 {note}")

        def fmt_pct(val, decimals=1):
            return f"{val:.{decimals}f}%" if pd.notna(val) else "N/A"

        def metric_status(val, watch_fn, severe_fn):
            if pd.isna(val):
                return "Not Reported", "off"
            if severe_fn(val):
                return "Severe Threshold", "inverse"
            if watch_fn(val):
                return "Watch Threshold", "inverse"
            return "Within Benchmark", "normal"

        sub_ov, sub_c, sub_a, sub_e, sub_l, sub_s = st.tabs([
            "1. Overview & 5-Gate Scorecard",
            "2. C — Capital Adequacy",
            "3. A — Asset Quality & CRE",
            "4. E — Earnings & Efficiency",
            "5. L — Liquidity & Funding",
            "6. S — Sensitivity to Market Risk",
        ])

        # SUB-TAB 1: OVERVIEW & 5-GATE SCORECARD
        with sub_ov:
            latest = hist.iloc[-1]
            addr_parts = [
                str(bank_meta["street_address"])
                for _ in [0]
                if pd.notna(bank_meta["street_address"])
            ]
            city_st_zip = f"{bank_meta['state'] or ''} {str(bank_meta['zip_code'] or '').replace('nan', '')}".strip()
            full_addr = (
                ", ".join(addr_parts + [city_st_zip])
                if (addr_parts or city_st_zip)
                else "Address N/A"
            )

            bhc_info_str = "Independent Institution (No Top-Tier BHC)"
            bhc_latest_row = None
            if parent_rssd:
                bhc_tables = run_query(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name IN"
                    " ('holding_companies', 'bhc_quarterly_metrics')"
                )["name"].tolist()
                if "holding_companies" in bhc_tables:
                    bhc_df = run_query(
                        "SELECT * FROM holding_companies WHERE parent_rssd_id = ?",
                        (parent_rssd,),
                    )
                    if not bhc_df.empty:
                        b = bhc_df.iloc[0]
                        tkr = f" | Ticker: **{b['ticker']}**" if pd.notna(b["ticker"]) else ""
                        lei = f" | LEI: `{b['lei']}`" if pd.notna(b["lei"]) else ""
                        cik = f" | SEC CIK: `{b['sec_cik']}`" if pd.notna(b["sec_cik"]) else ""
                        prm = f" | PERMCO: `{int(b['permco'])}`" if pd.notna(b["permco"]) else ""
                        bhc_info_str = (
                            f"**{b['bhc_name'] or 'Parent BHC'}** (RSSD"
                            f" #{parent_rssd}{tkr}{lei}{prm}{cik})"
                        )
                    else:
                        bhc_info_str = f"Parent BHC RSSD #{parent_rssd}"
                else:
                    bhc_info_str = f"Parent BHC RSSD #{parent_rssd}"

                if "bhc_quarterly_metrics" in bhc_tables:
                    bhc_q = run_query(
                        "SELECT * FROM bhc_quarterly_metrics WHERE parent_rssd_id = ?"
                        " ORDER BY report_date DESC LIMIT 1",
                        (parent_rssd,),
                    )
                    if not bhc_q.empty:
                        bhc_latest_row = bhc_q.iloc[0]

            st.markdown(
                f"**Institution:** {bank_meta['bank_name']} &nbsp;|&nbsp; **FDIC"
                f" Cert:** #{int(float(bank_meta['cert_number'])) if pd.notna(bank_meta['cert_number']) else 'N/A'}"
                f" &nbsp;|&nbsp; **RSSD ID:** {selected_rssd} &nbsp;|&nbsp;"
                f" **Address:** {full_addr}\n\n**Parent Holding Company:**"
                f" {bhc_info_str}"
            )

            st.markdown(
                f'<div class="sla-focal-label">5 Key Troubled-Bank Indicators ({latest["report_date"]})</div>',
                unsafe_allow_html=True,
            )
            t1, t2, t3, t4, t5 = st.columns(5)

            tx_lbl, tx_col = metric_status(latest["texas_pct"], lambda x: x > 50, lambda x: x > 100)
            t1.metric("1. Texas Ratio", fmt_pct(latest["texas_pct"], 1), tx_lbl, delta_color=tx_col)

            lev_lbl, lev_col = metric_status(latest["leverage_pct"], lambda x: x < 5.0, lambda x: x < 4.0)
            t2.metric("2. Tier 1 Leverage", fmt_pct(latest["leverage_pct"], 2), lev_lbl, delta_color=lev_col)

            npa_lbl, npa_col = metric_status(latest["npa_pct"], lambda x: x > 2.0, lambda x: x > 5.0)
            t3.metric("3. Noncurrent / Assets", fmt_pct(latest["npa_pct"], 2), npa_lbl, delta_color=npa_col)

            cre_lbl, cre_col = metric_status(latest["cre_pct"], lambda x: x > 250, lambda x: x > 300)
            t4.metric("4. CRE / Capital", fmt_pct(latest["cre_pct"], 0), cre_lbl, delta_color=cre_col)

            unrl_lbl, unrl_col = metric_status(latest["unrl_gl_cet1_pct"], lambda x: x < -25, lambda x: x < -50)
            t5.metric("5. Unrl G/L / CET1", fmt_pct(latest["unrl_gl_cet1_pct"], 1), unrl_lbl, delta_color=unrl_col)

            scor_val = latest.get("scor_proxy", float("nan"))
            scor_lbl, scor_col = metric_status(scor_val, lambda x: x >= 50.0, lambda x: x >= 75.0)
            scor_disp = f"{scor_val:.1f}" if pd.notna(scor_val) else "N/A"

            st.markdown(
                f'<div class="sla-focal-label">Balance Sheet, Earnings &amp; SCOR Snapshot ({latest["report_date"]})</div>',
                unsafe_allow_html=True,
            )
            k1, k2, k3, k4, k5, k6 = st.columns(6)
            k1.metric("Total Assets", f"${latest['assets_m']:,.1f} M")
            k2.metric("Total Liabilities", f"${latest['liabilities_m']:,.1f} M")
            k3.metric("Total Equity", f"${latest['equity_m']:,.1f} M")
            k4.metric("Total Deposits", f"${latest['deposits_m']:,.1f} M")
            k5.metric("Annualized ROA", fmt_pct(latest["roa_pct"], 2))
            k6.metric("SCOR Proxy (0–100)", scor_disp, scor_lbl, delta_color=scor_col)

            if bhc_latest_row is not None:
                st.caption(
                    "Consolidated Parent Holding Company (FR Y-9C —"
                    f" {bhc_latest_row['report_date']}): Assets"
                    f" ${bhc_latest_row['total_assets']/1e6:,.2f}B | CET1"
                    f" {bhc_latest_row['cet1_ratio']*100:.2f}% | Tier 1 Lev"
                    f" {bhc_latest_row['tier1_leverage_ratio']*100:.2f}% | Texas Ratio"
                    f" {bhc_latest_row['texas_ratio']*100:.1f}% | Bank Z-Score"
                    f" {bhc_latest_row['bank_z_score']:.1f}"
                )

            scorecard_df = pd.DataFrame([
                {
                    "Key Troubled-Bank Metric": "1. Texas Ratio (Tangible Eq + ACL)",
                    "Latest Value": fmt_pct(latest["texas_pct"], 1),
                    "Watch Threshold": "> 50.0%",
                    "Severe / Regulatory Trigger": "> 100.0%",
                    "Status": tx_lbl,
                },
                {
                    "Key Troubled-Bank Metric": "2. Tier 1 Leverage Ratio (PCA)",
                    "Latest Value": fmt_pct(latest["leverage_pct"], 2),
                    "Watch Threshold": "< 5.00% (Well Cap)",
                    "Severe / Regulatory Trigger": "< 4.00% (Undercap) / ≤ 2.00% (Critical)",
                    "Status": lev_lbl,
                },
                {
                    "Key Troubled-Bank Metric": "3. Noncurrent Assets / Total Assets",
                    "Latest Value": fmt_pct(latest["npa_pct"], 2),
                    "Watch Threshold": "> 2.00%",
                    "Severe / Regulatory Trigger": "> 5.00%",
                    "Status": npa_lbl,
                },
                {
                    "Key Troubled-Bank Metric": "4. CRE Concentration / (Tier 1 + ACL)",
                    "Latest Value": fmt_pct(latest["cre_pct"], 0),
                    "Watch Threshold": "> 250%",
                    "Severe / Regulatory Trigger": "> 300% (FIL-104-2006 Guidance)",
                    "Status": cre_lbl,
                },
                {
                    "Key Troubled-Bank Metric": "5. Unrealized AFS+HTM G/L vs. CET1",
                    "Latest Value": fmt_pct(latest["unrl_gl_cet1_pct"], 1),
                    "Watch Threshold": "< -25.0%",
                    "Severe / Regulatory Trigger": "< -50.0% / < -100.0% (Full Erosion)",
                    "Status": unrl_lbl,
                },
                {
                    "Key Troubled-Bank Metric": "6. FDIC SCOR Proxy (12-Factor Index)",
                    "Latest Value": scor_disp,
                    "Watch Threshold": "≥ 50.0",
                    "Severe / Regulatory Trigger": "≥ 75.0 (High 1-Yr Downgrade Risk)",
                    "Status": scor_lbl,
                },
            ])
            st.dataframe(scorecard_df, use_container_width=True, hide_index=True)

            c1, c2 = st.columns(2)
            with c1:
                chart_df = hist.rename(columns={
                    "texas_pct": "Texas Ratio (%)",
                    "leverage_pct": "Tier 1 Leverage (%)",
                    "npa_pct": "Noncurrent / Assets (%)",
                    "unrl_gl_cet1_pct": "Unrl G/L / CET1 (%)",
                    "uninsured_pct": "Uninsured Dep (%)",
                })
                fig_ratios = px.line(
                    chart_df,
                    x="report_date",
                    y=[
                        "Texas Ratio (%)",
                        "Tier 1 Leverage (%)",
                        "Noncurrent / Assets (%)",
                        "Unrl G/L / CET1 (%)",
                        "Uninsured Dep (%)",
                    ],
                    markers=True,
                    color_discrete_sequence=PASTEL_PRIMARY_PALETTE,
                    title="Core Troubled-Bank & Funding Trajectory (%)",
                    labels={
                        "value": "Percentage (%)",
                        "report_date": "Quarter",
                        "variable": "Metric",
                    },
                )
                fig_ratios.add_hline(y=0.0, line_dash="dot", line_color=BORDER_GREY)
                fig_ratios.update_traces(line=dict(width=3), marker=dict(size=7))
                st.plotly_chart(style_sla_chart(fig_ratios), use_container_width=True)
                if show_notes:
                    st.caption(f"💡 {CHART_NOTES['overview_5gate']}")

            with c2:
                bs_df = hist.rename(columns={
                    "assets_m": "Total Assets ($M)",
                    "liabilities_m": "Total Liabilities ($M)",
                    "deposits_m": "Total Deposits ($M)",
                    "equity_m": "Total Equity ($M)",
                })
                fig_bs = px.line(
                    bs_df,
                    x="report_date",
                    y=[
                        "Total Assets ($M)",
                        "Total Liabilities ($M)",
                        "Total Deposits ($M)",
                        "Total Equity ($M)",
                    ],
                    markers=True,
                    color_discrete_sequence=PASTEL_PRIMARY_PALETTE[:4],
                    title="Balance Sheet Trajectory ($ Millions)",
                    labels={
                        "value": "$ Millions",
                        "report_date": "Quarter",
                        "variable": "Component",
                    },
                )
                fig_bs.update_traces(line=dict(width=3), marker=dict(size=7))
                st.plotly_chart(style_sla_chart(fig_bs), use_container_width=True)
                if show_notes:
                    st.caption(f"💡 {CHART_NOTES['overview_bs']}")

        # SUB-TAB 2: C — CAPITAL ADEQUACY & SOLVENCY SCORES (RATIONALIZED)
        with sub_c:
            plot_multi_box(
                {
                    "total_rbc_pct": "Total Risk-Based Capital (%)",
                    "cet1_pct": "Reported CET1 (%)",
                    "adj_cet1_pct": "Adjusted CET1 (incl. Unrl G/L, %)",
                    "leverage_pct": "Tier 1 Leverage (%)",
                },
                "Regulatory Capital Stack (%)",
                "Ratio (%)",
                refs=[
                    (10.0, "10% Well-Cap Total RBC", "dot", SLATE_BLUE),
                    (7.0, "7% CET1 + Buffer", "dash", CHARCOAL),
                    (4.0, "4% PCA Leverage Floor", "dash", "#B91C1C"),
                ],
                note=CHART_NOTES["cap_stack"],
            )

            r2c1, r2c2 = st.columns(2)
            with r2c1:
                plot_box(
                    "scor_proxy",
                    "FDIC SCOR Proxy — 12-Factor Downgrade Risk Index (0–100)",
                    "SCOR Proxy",
                    PASTEL_PRIMARY_PALETTE[1],
                    [
                        (50.0, "50.0 Watch Threshold", "dash", SLATE_BLUE),
                        (75.0, "75.0 High Downgrade Risk", "dot", "#B91C1C"),
                    ],
                    note=CHART_NOTES["scor_proxy"],
                )
            with r2c2:
                plot_box(
                    "composite_camels_z",
                    "Composite CAMELS Z-Score (Peer Multi-Factor)",
                    "Composite Z",
                    PASTEL_PRIMARY_PALETTE[0],
                    [
                        (1.50, "+1.50 Severe Outlier", "dash", SLATE_BLUE),
                        (2.00, "+2.00 Acute Distress", "dot", CHARCOAL),
                    ],
                    note=CHART_NOTES["camels_z"],
                )

            r3c1, r3c2 = st.columns(2)
            with r3c1:
                plot_box(
                    "bank_z_score",
                    "Bank Z-Score (Distance to Default)",
                    "Bank Z-Score",
                    PASTEL_PRIMARY_PALETTE[3],
                    [(10.0, "< 10.0 Thin Cushion", "dash", CHARCOAL)],
                    note=CHART_NOTES["bank_z"],
                )
            with r3c2:
                plot_box(
                    "altman_z_prime",
                    "Modified Altman Z''-Score",
                    "Altman Z''",
                    PASTEL_PRIMARY_PALETTE[2],
                    [
                        (2.60, "2.60 Safe Zone", "dash", SLATE_BLUE),
                        (1.10, "1.10 Distress Zone", "dot", CHARCOAL),
                    ],
                    note=CHART_NOTES["altman_z"],
                )

        # SUB-TAB 3: A — ASSET QUALITY & CRE CONCENTRATIONS (RATIONALIZED)
        with sub_a:
            a_comb1, a_comb2 = st.columns(2)
            with a_comb1:
                plot_multi_box(
                    {
                        "cre_pct": "Total CRE / (Tier 1 + ACL) (%)",
                        "cd_pct": "C&D / (Tier 1 + ACL) (%)",
                    },
                    "CRE & Construction Concentration (% of Tier 1 + ACL)",
                    "% of Tier 1 + ACL",
                    refs=[
                        (300.0, "300% CRE Guidance", "dash", "#B91C1C"),
                        (100.0, "100% C&D Guidance", "dot", CHARCOAL),
                    ],
                    note=CHART_NOTES["cre_cd"],
                )
            with a_comb2:
                plot_multi_box(
                    {
                        "npa_pct": "Noncurrent Assets / Total Assets (%)",
                        "nco_pct": "Annualized Net Charge-Offs (%)",
                    },
                    "Problem Assets vs. Realized Charge-Offs (%)",
                    "Rate (%)",
                    refs=[
                        (2.0, "2.0% NPA Stress", "dash", CHARCOAL),
                        (1.0, "1.0% Elevated NCO", "dot", "#B91C1C"),
                    ],
                    note=CHART_NOTES["npa_nco"],
                )

            cr1c1, cr1c2 = st.columns(2)
            with cr1c1:
                plot_box(
                    "texas_pct",
                    "Texas Ratio (%) — Tangible Equity + ACL",
                    "Texas Ratio (%)",
                    PASTEL_PRIMARY_PALETTE[1],
                    [
                        (50.0, "50% Elevated Strain", "dash", SLATE_BLUE),
                        (100.0, "100% High Failure Risk", "dot", CHARCOAL),
                    ],
                    note=CHART_NOTES["texas_ratio"],
                )
            with cr1c2:
                plot_box(
                    "acl_cov_pct",
                    "Allowance for Credit Losses (ACL) / NPLs (%)",
                    "ACL / NPL (%)",
                    PASTEL_PRIMARY_PALETTE[4],
                    [(100.0, "100% Full Reserve Coverage", "dash", SLATE_BLUE)],
                    note=CHART_NOTES["acl_npl"],
                )

            cr2c1, cr2c2 = st.columns(2)
            with cr2c1:
                plot_box(
                    "cre_3yr_growth_pct",
                    "3-Year (12Q) CRE Loan Growth (%)",
                    "3Y CRE Growth (%)",
                    PASTEL_PRIMARY_PALETTE[0],
                    [(50.0, "50% FIL-104-2006 Rapid Growth", "dash", CHARCOAL)],
                    note=CHART_NOTES["cre_growth_3y"],
                )
            with cr2c2:
                plot_box(
                    "z_hist_npl",
                    "12-Quarter Rolling NPL Z-Score",
                    "Rolling Z (SD)",
                    PASTEL_PRIMARY_PALETTE[1],
                    [(2.00, "+2.00 SD Credit Break", "dash", CHARCOAL)],
                    note=CHART_NOTES["npl_z"],
                )

            cr5c1, cr5c2 = st.columns(2)
            with cr5c1:
                if hist["ndfi_m"].dropna().empty and hist["ndfi_unused_m"].dropna().empty:
                    st.info("**NDFI Funded Loans & Unused Commitments ($M):** Not reported.")
                else:
                    ndfi_vol_df = hist.rename(columns={
                        "ndfi_m": "Funded NDFI Loans ($M)",
                        "ndfi_unused_m": "Unused NDFI Commitments ($M)",
                    })
                    y_ndfi_cols = ["Funded NDFI Loans ($M)"]
                    if not hist["ndfi_unused_m"].dropna().empty:
                        y_ndfi_cols.append("Unused NDFI Commitments ($M)")
                    fig_ndfi_vol = px.line(
                        ndfi_vol_df,
                        x="report_date",
                        y=y_ndfi_cols,
                        markers=True,
                        color_discrete_sequence=[PASTEL_PRIMARY_PALETTE[0], PASTEL_PRIMARY_PALETTE[1]],
                        title="NDFI Funded Loans vs. Unused Commitments ($ Millions)",
                        labels={"value": "$ Millions", "report_date": "Quarter", "variable": "Exposure"},
                    )
                    fig_ndfi_vol.update_traces(line=dict(width=3), marker=dict(size=7))
                    st.plotly_chart(style_sla_chart(fig_ndfi_vol), use_container_width=True)
                    if show_notes:
                        st.caption(f"💡 {CHART_NOTES['ndfi_vol']}")

            with cr5c2:
                plot_box(
                    "ndfi_cap_pct",
                    "NDFI Loans / (Tier 1 Capital + ACL) (%)",
                    "NDFI / Cap (%)",
                    PASTEL_PRIMARY_PALETTE[1],
                    [(100.0, "100% Capital Concentration", "dash", CHARCOAL)],
                    note=CHART_NOTES["ndfi_cap"],
                )

            ndfi_view = st.radio(
                "NDFI Breakdown View ($ Millions)",
                ["Funded Loans", "Unused Commitments", "Total Exposure (Funded + Unused)"],
                horizontal=True,
                key="t2_ndfi_view",
            )

            funded_cols = ["ndfi_mortgage_m", "ndfi_business_m", "ndfi_pe_m", "ndfi_consumer_m", "ndfi_other_m"]
            unused_cols = ["ndfi_u_mortgage_m", "ndfi_u_business_m", "ndfi_u_pe_m", "ndfi_u_consumer_m", "ndfi_u_other_m"]
            type_labels = [
                "Mortgage NDFI ($M)",
                "Business NDFI ($M)",
                "Pvt. Equity NDFI ($M)",
                "Consumer NDFI ($M)",
                "Other NDFI ($M)",
            ]

            plot_df = pd.DataFrame({"report_date": hist["report_date"]})
            if ndfi_view == "Funded Loans":
                for lbl, c in zip(type_labels, funded_cols):
                    plot_df[lbl] = hist[c]
            elif ndfi_view == "Unused Commitments":
                for lbl, c in zip(type_labels, unused_cols):
                    plot_df[lbl] = hist[c]
            else:
                for lbl, fc, uc in zip(type_labels, funded_cols, unused_cols):
                    both_na = hist[fc].isna() & hist[uc].isna()
                    plot_df[lbl] = (hist[fc].fillna(0) + hist[uc].fillna(0)).where(~both_na)

            plot_df = plot_df.dropna(subset=type_labels, how="all")

            if plot_df.empty:
                st.info(
                    f"**NDFI {ndfi_view} by Type ($ Millions):** Disaggregated Schedule RC-C Memo 10 (`PV05`–`PV09`) and RC-L Item 1.e.(3) (`PV12`–`PV16`) are reported starting Q4 2024 by banks with ≥ $10B in assets."
                )
            else:
                latest_ndfi_eq = hist["ndfi_equity_pct"].dropna()
                latest_tot_exp = hist["ndfi_tot_exp_cap_pct"].dropna()
                title_notes = []
                if not latest_ndfi_eq.empty:
                    title_notes.append(f"NDFI / Equity: {latest_ndfi_eq.iloc[-1]:.1f}%")
                if not latest_tot_exp.empty:
                    title_notes.append(f"Total Exposure / Cap: {latest_tot_exp.iloc[-1]:.1f}%")
                suffix = f" — {' | '.join(title_notes)}" if title_notes else ""

                fig_ndfi_mix = px.line(
                    plot_df,
                    x="report_date",
                    y=type_labels,
                    markers=True,
                    color_discrete_sequence=PASTEL_PRIMARY_PALETTE,
                    title=f"NDFI {ndfi_view} by Type ($ Millions){suffix}",
                    labels={
                        "value": "$ Millions",
                        "report_date": "Quarter",
                        "variable": "NDFI Type",
                    },
                )
                fig_ndfi_mix.update_traces(line=dict(width=3), marker=dict(size=7))
                st.plotly_chart(style_sla_chart(fig_ndfi_mix), use_container_width=True)
                if show_notes:
                    st.caption(f"💡 {CHART_NOTES['ndfi_mix']}")

        # SUB-TAB 4: E — EARNINGS & EFFICIENCY (RATIONALIZED)
        with sub_e:
            e_comb1, e_comb2 = st.columns(2)
            with e_comb1:
                plot_multi_box(
                    {
                        "ppnr_pct": "PPNR / Assets (%)",
                        "roa_pct": "Annualized ROA (%)",
                    },
                    "Core Earnings Waterfall: PPNR vs. ROA (% of Assets)",
                    "% of Assets",
                    refs=[
                        (1.5, "1.5% Strong PPNR", "dot", SLATE_BLUE),
                        (1.0, "1.0% Strong ROA", "dash", CHARCOAL),
                        (0.0, "0% Breakeven", "dot", "#B91C1C"),
                    ],
                    note=CHART_NOTES["ppnr_roa"],
                )
            with e_comb2:
                plot_multi_box(
                    {
                        "nim_pct": "Annualized NIM (%)",
                        "cod_pct": "Cost of Deposits (%)",
                    },
                    "Spread vs. Funding Cost: NIM & Cost of Deposits (%)",
                    "Rate (%)",
                    note=CHART_NOTES["nim_cod"],
                )

            e2c1, e2c2 = st.columns(2)
            with e2c1:
                plot_box(
                    "rotce_pct",
                    "Return on Tangible Common Equity — ROTCE (%)",
                    "ROTCE (%)",
                    PASTEL_PRIMARY_PALETTE[3],
                    [
                        (12.0, "12% Strong Franchise", "dash", SLATE_BLUE),
                        (8.0, "8% Cost-of-Equity Hurdle", "dot", CHARCOAL),
                        (0.0, "0% Breakeven", "dot", "#B91C1C"),
                    ],
                    note=CHART_NOTES["rotce"],
                )
            with e2c2:
                plot_box(
                    "efficiency_pct",
                    "Efficiency Ratio (%) — Noninterest Expense / Total Revenue",
                    "Efficiency Ratio (%)",
                    PASTEL_PRIMARY_PALETTE[2],
                    [
                        (65.0, "65% Strong Benchmark", "dash", SLATE_BLUE),
                        (80.0, "80% Weak Operating Efficiency", "dot", "#B91C1C"),
                    ],
                    note=CHART_NOTES["efficiency"],
                )

            e3c1, e3c2 = st.columns(2)
            with e3c1:
                plot_box(
                    "fee_inc_pct",
                    "Fee Income Mix — Noninterest Income / Total Revenue (%)",
                    "Fee Income (%)",
                    PASTEL_PRIMARY_PALETTE[4],
                    note=CHART_NOTES["fee_inc"],
                )
            with e3c2:
                plot_box(
                    "op_lev_pct",
                    "Operating Leverage YoY (Rev Growth - Exp Growth, %)",
                    "Operating Leverage (%)",
                    PASTEL_PRIMARY_PALETTE[2],
                    [(0.0, "0% Positive Leverage Line", "dash", CHARCOAL)],
                    note=CHART_NOTES["op_lev"],
                )

        # SUB-TAB 5: L — LIQUIDITY & FUNDING (RATIONALIZED)
        with sub_l:
            l_comb1, l_comb2 = st.columns(2)
            with l_comb1:
                plot_multi_box(
                    {
                        "uninsured_pct": "Uninsured Deposits (%)",
                        "nib_pct": "Non-Interest-Bearing (NIB) (%)",
                        "brokered_pct": "Brokered Deposits (%)",
                    },
                    "Deposit Franchise & Stability (% of Total Deposits)",
                    "% of Deposits",
                    refs=[
                        (50.0, "50% High Uninsured", "dash", "#B91C1C"),
                        (20.0, "20% NIB Core Benchmark", "dot", SLATE_BLUE),
                    ],
                    note=CHART_NOTES["dep_franchise"],
                )
            with l_comb2:
                plot_multi_box(
                    {
                        "liquid_ratio_pct": "Liquid Assets / Assets (%)",
                        "fhlb_assets_pct": "FHLB Advances / Assets (%)",
                    },
                    "Liquidity Cushion vs. FHLB Borrowing (% of Assets)",
                    "% of Assets",
                    refs=[
                        (15.0, "15% FHLB Watch", "dash", "#B91C1C"),
                        (12.0, "12% Thin Liquidity", "dot", CHARCOAL),
                    ],
                    note=CHART_NOTES["liq_fhlb"],
                )

            l2c1, l2c2 = st.columns(2)
            with l2c1:
                liq_df = hist.rename(columns={
                    "uninsured_m": "Uninsured Deposits ($M)",
                    "liquid_m": "Liquid Assets ($M)",
                })
                fig_liq = px.line(
                    liq_df,
                    x="report_date",
                    y=["Uninsured Deposits ($M)", "Liquid Assets ($M)"],
                    markers=True,
                    color_discrete_sequence=[
                        PASTEL_PRIMARY_PALETTE[1],
                        PASTEL_PRIMARY_PALETTE[3],
                    ],
                    title="Uninsured Deposits vs. Liquid Assets ($ Millions)",
                    labels={
                        "value": "$ Millions",
                        "report_date": "Quarter",
                        "variable": "Series",
                    },
                )
                fig_liq.update_traces(line=dict(width=3), marker=dict(size=7))
                st.plotly_chart(style_sla_chart(fig_liq), use_container_width=True)
                if show_notes:
                    st.caption(f"💡 {CHART_NOTES['unins_vs_liq']}")
            with l2c2:
                plot_box(
                    "ltd_pct",
                    "Loans-to-Deposits Ratio (%)",
                    "Loans / Deposits (%)",
                    PASTEL_PRIMARY_PALETTE[2],
                    [
                        (90.0, "90% Funding Stretch", "dash", SLATE_BLUE),
                        (100.0, "100% Fully Loaned-Up", "dot", CHARCOAL),
                    ],
                    note=CHART_NOTES["ltd"],
                )

            l3c1, l3c2 = st.columns(2)
            with l3c1:
                plot_box(
                    "z_hist_uninsured_qoq",
                    "12Q Rolling Uninsured Deposit Growth Z-Score",
                    "Rolling Z (SD)",
                    PASTEL_PRIMARY_PALETTE[0],
                    [
                        (2.0, "+2.0 SD Inflow Spike", "dash", SLATE_BLUE),
                        (-2.0, "-2.0 SD Run Outflow", "dot", CHARCOAL),
                    ],
                    note=CHART_NOTES["unins_z"],
                )
            with l3c2:
                if hist["repos_m"].dropna().empty and hist["rev_repos_m"].dropna().empty:
                    st.info("**Repos & Reverse Repos ($M):** Re-run `2_build_database.py` to populate RC 14.b / 3.b.")
                else:
                    repo_df = hist.rename(columns={
                        "repos_m": "Repos / Liabilities ($M)",
                        "rev_repos_m": "Reverse Repos / Assets ($M)",
                    })
                    fig_repo = px.line(
                        repo_df,
                        x="report_date",
                        y=["Repos / Liabilities ($M)", "Reverse Repos / Assets ($M)"],
                        markers=True,
                        color_discrete_sequence=[PASTEL_PRIMARY_PALETTE[1], PASTEL_PRIMARY_PALETTE[0]],
                        title="Repurchase & Reverse Repurchase Agreements ($ Millions)",
                        labels={"value": "$ Millions", "report_date": "Quarter", "variable": "Instrument"},
                    )
                    fig_repo.update_traces(line=dict(width=3), marker=dict(size=7))
                    st.plotly_chart(style_sla_chart(fig_repo), use_container_width=True)
                    if show_notes:
                        st.caption(f"💡 {CHART_NOTES['repos']}")

        # SUB-TAB 6: S — SENSITIVITY TO MARKET RISK (RATIONALIZED)
        with sub_s:
            s1c1, s1c2 = st.columns(2)
            with s1c1:
                gl_df = hist.rename(columns={
                    "afs_gl_m": "AFS Unrealized G/L ($M)",
                    "htm_gl_m": "HTM Unrealized G/L ($M)",
                })
                fig_gl = px.line(
                    gl_df,
                    x="report_date",
                    y=["AFS Unrealized G/L ($M)", "HTM Unrealized G/L ($M)"],
                    markers=True,
                    color_discrete_sequence=[
                        PASTEL_PRIMARY_PALETTE[0],
                        PASTEL_PRIMARY_PALETTE[1],
                    ],
                    title="Unrealized AFS & HTM Securities Gain/Loss ($ Millions)",
                    labels={
                        "value": "Unrealized G/L ($M)",
                        "report_date": "Quarter",
                        "variable": "Portfolio",
                    },
                )
                fig_gl.add_hline(y=0.0, line_dash="dash", line_color=CHARCOAL)
                fig_gl.update_traces(line=dict(width=3), marker=dict(size=7))
                st.plotly_chart(style_sla_chart(fig_gl), use_container_width=True)
                if show_notes:
                    st.caption(f"💡 {CHART_NOTES['unrl_dollars']}")
            with s1c2:
                plot_box(
                    "unrl_gl_cet1_pct",
                    "Combined AFS + HTM Unrealized G/L (% of CET1 Capital)",
                    "% of CET1 Capital",
                    PASTEL_PRIMARY_PALETTE[4],
                    [
                        (-25.0, "-25% AOCI Watch", "dash", SLATE_BLUE),
                        (-50.0, "-50% Severe Capital Drag", "dot", CHARCOAL),
                        (-100.0, "-100% Full CET1 Erosion", "dot", "#B91C1C"),
                    ],
                    note=CHART_NOTES["unrl_cet1"],
                )

            plot_multi_box(
                {
                    "res_1_4_pct": "1–4 Family Residential Mortgages (% Assets)",
                    "rmbs_pct": "RMBS (% Assets)",
                },
                "Long-Duration Residential Exposure (% of Total Assets)",
                "% of Assets",
                refs=[(25.0, "25% Extension-Risk Watch", "dash", CHARCOAL)],
                note=CHART_NOTES["res_duration"],
            )


# ==========================================
# TAB 3: REGULATED STABLECOINS & DEPOSIT TOKENS
# ==========================================
with tab3:
    st.markdown(
        f'<div class="sla-section-title">{ICON_CHAIN}Regulated USD Stablecoins &amp; {ICON_DOLLAR}Bank-Issued Deposit Tokens</div>',
        unsafe_allow_html=True,
    )

    with st.expander(
        "Issuing Banks, Trust Charters & Token Directory (Click to Expand)"
    ):
        st.markdown("""
#### 1. Regulated Payment Stablecoins (Public Blockchain Tokens)
* **`USDC` (USD Coin):** Issued by **Circle** (National Trust Bank Charter applicant / state money transmitter & reserve custody at **BNY Mellon** and **BlackRock**).
* **`RLUSD` (Ripple USD):** Issued by **Standard Custody & Trust Company, LLC** (New York State Limited Purpose Trust Charter regulated by **NYDFS**).
* **`USDG` (Global Dollar):** Issued by **Paxos Trust Company** (National / NYDFS-regulated Trust Company).
* **`PYUSD` (PayPal USD):** Issued by **Paxos Trust Company** on behalf of PayPal (**OCC / NYDFS** supervised trust charter).
* **`USDP` (Pax Dollar):** Issued by **Paxos Trust Company** (**OCC / NYDFS** supervised trust charter).
* **`SOFID` (SoFiUSD):** Issued by **SoFi Bank, N.A.** (Federally chartered National Bank regulated by the **OCC** and **Federal Reserve**).
* **`USDTB` (Ethena USDtb):** Issued by **Anchorage Digital Bank, N.A.** (Federally chartered National Trust Bank regulated by the **OCC**).
* **`USAT` (Tether USAT):** Issued by **Anchorage Digital Bank, N.A.** (Federally chartered National Trust Bank regulated by the **OCC**).
* **`GUSD` (Gemini Dollar):** Issued by **Gemini Trust Company, LLC** (New York State Limited Purpose Trust Charter regulated by **NYDFS**).

---

#### 2. Bank-Issued Deposit Tokens & Digital-Rail Charters
* **`EREBOR` (Erebor Bank, N.A. — Cert #59378):** Federally chartered National Bank (**OCC / FDIC**) focused on digital-asset and tokenized deposit settlement rails (sourced automatically from FFIEC Call Reports).
* **`ANCHORAGE` (Anchorage Digital Bank, N.A. — Cert #59315):** Federally chartered National Trust Bank (**OCC**).
* **`CUSTODIA` (Custodia Bank — Cert #59337):** Wyoming Special Purpose Depository Institution (**SPDI**).
* **`CUBI-CBIT` (Customers Bank — Cert #34444):** State Member Bank (**Federal Reserve / PA**) operating the CBIT tokenized instant payment network.
* **`JPMD` (JPM Coin / Kinexys Digital Payments):** Issued by **JPMorgan Chase Bank, N.A.** (**OCC / Federal Reserve**) on permissioned institutional ledgers (ingested via `deposit_tokens_manual.csv` when disclosed).
""")

    table_check = run_query(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='stablecoin_metrics'"
    )
    if table_check.empty:
        st.info(
            "No stablecoin_metrics table found yet. Run 2_build_database.py to populate it."
        )
    else:
        st_df = run_query("SELECT * FROM stablecoin_metrics ORDER BY report_date ASC")
        st_df["supply_billions"] = (
            pd.to_numeric(st_df["circulating_balance"], errors="coerce") / 1e9
        )

        is_deposit_token = st_df["charter_type"].str.contains(
            "Deposit Token", case=False, na=False
        ) | st_df["symbol"].isin(["EREBOR", "ANCHORAGE", "CUSTODIA", "CUBI-CBIT", "JPMD", "CITI", "BNY"])
        stablecoins_only = st_df[~is_deposit_token].copy()
        deposit_tokens_only = st_df[is_deposit_token].copy()

        bar_palette = [
            SLATE_BLUE,
            STEEL_BLUE,
            CHARCOAL,
            MED_DARK_BLUE,
            BLUE_GREY,
            "#5C85B5",
            "#37474F",
            "#607D8B",
        ]

        st.markdown(
            f"### {ICON_DOLLAR}1. Regulated Payment Stablecoins (Trust & Bank Issuers)",
            unsafe_allow_html=True,
        )
        if not stablecoins_only.empty:
            latest_sc_date = stablecoins_only["report_date"].max()
            latest_sc = stablecoins_only[
                stablecoins_only["report_date"] == latest_sc_date
            ].copy()

            k1, k2, k3 = st.columns(3)
            k1.metric(
                f"Circulating Stablecoin Supply ({latest_sc_date})",
                f"${latest_sc['circulating_balance'].sum() / 1e9:,.2f} B",
            )
            k2.metric(
                "Quarterly Gross Issuances",
                f"+${latest_sc['gross_issuances_qoq'].sum() / 1e9:,.2f} B",
            )
            k3.metric(
                "Quarterly Gross Redemptions",
                f"-${latest_sc['gross_redemptions_qoq'].sum() / 1e9:,.2f} B",
            )

            fig_sc = px.bar(
                stablecoins_only,
                x="report_date",
                y="supply_billions",
                color="symbol",
                color_discrete_sequence=bar_palette,
                title="Regulated Payment Stablecoins: Quarter-End Circulating Balance ($ Billions)",
                labels={
                    "supply_billions": "Circulating Supply ($B)",
                    "report_date": "Quarter",
                    "symbol": "Stablecoin",
                },
            )
            st.plotly_chart(style_sla_chart(fig_sc), use_container_width=True)

            disp_sc = latest_sc[[
                "symbol",
                "issuer",
                "charter_type",
                "regulator",
                "circulating_balance",
                "gross_issuances_qoq",
                "gross_redemptions_qoq",
                "balance_growth_qoq",
                "balance_growth_yoy",
            ]].copy()
            disp_sc["Circulating ($B)"] = (disp_sc["circulating_balance"] / 1e9).round(2)
            disp_sc["Issued QoQ ($B)"] = (disp_sc["gross_issuances_qoq"] / 1e9).round(2)
            disp_sc["Redeemed QoQ ($B)"] = (disp_sc["gross_redemptions_qoq"] / 1e9).round(2)
            disp_sc["QoQ Growth (%)"] = (disp_sc["balance_growth_qoq"] * 100).round(1)
            disp_sc["YoY Growth (%)"] = (disp_sc["balance_growth_yoy"] * 100).round(1)

            st.dataframe(
                disp_sc[[
                    "symbol",
                    "issuer",
                    "charter_type",
                    "regulator",
                    "Circulating ($B)",
                    "Issued QoQ ($B)",
                    "Redeemed QoQ ($B)",
                    "QoQ Growth (%)",
                    "YoY Growth (%)",
                ]],
                use_container_width=True,
                hide_index=True,
            )

        st.divider()

        st.markdown(
            f"### {ICON_CHAIN}2. Bank-Issued Deposit Tokens & Digital-Rail Charters",
            unsafe_allow_html=True,
        )
        if deposit_tokens_only.empty:
            st.info(
                "No Deposit Token records loaded yet. Re-run `2_build_database.py` to pull FFIEC digital-rail bank charters or add `deposit_tokens_manual.csv`."
            )
        else:
            latest_dt_date = deposit_tokens_only["report_date"].max()
            latest_dt = deposit_tokens_only[
                deposit_tokens_only["report_date"] == latest_dt_date
            ].copy()

            d1, d2, d3 = st.columns(3)
            d1.metric(
                f"Circulating Deposit Tokens ({latest_dt_date})",
                f"${latest_dt['circulating_balance'].sum() / 1e9:,.2f} B",
            )
            d2.metric(
                "Quarterly Gross Issuances",
                f"+${latest_dt['gross_issuances_qoq'].sum() / 1e9:,.2f} B",
            )
            d3.metric(
                "Quarterly Gross Redemptions",
                f"-${latest_dt['gross_redemptions_qoq'].sum() / 1e9:,.2f} B",
            )

            fig_dt = px.bar(
                deposit_tokens_only,
                x="report_date",
                y="supply_billions",
                color="symbol",
                color_discrete_sequence=bar_palette,
                title="Bank Deposit Tokens & Digital-Rail Charters: Quarter-End Balance ($ Billions)",
                labels={
                    "supply_billions": "Circulating Balance ($B)",
                    "report_date": "Quarter",
                    "symbol": "Institution / Token",
                },
            )
            st.plotly_chart(style_sla_chart(fig_dt), use_container_width=True)

            disp_dt = latest_dt[[
                "symbol",
                "issuer",
                "charter_type",
                "regulator",
                "circulating_balance",
                "gross_issuances_qoq",
                "gross_redemptions_qoq",
                "balance_growth_qoq",
                "balance_growth_yoy",
            ]].copy()
            disp_dt["Circulating ($B)"] = (disp_dt["circulating_balance"] / 1e9).round(2)
            disp_dt["Issued QoQ ($B)"] = (disp_dt["gross_issuances_qoq"] / 1e9).round(2)
            disp_dt["Redeemed QoQ ($B)"] = (disp_dt["gross_redemptions_qoq"] / 1e9).round(2)
            disp_dt["QoQ Growth (%)"] = (disp_dt["balance_growth_qoq"] * 100).round(1)
            disp_dt["YoY Growth (%)"] = (disp_dt["balance_growth_yoy"] * 100).round(1)

            st.dataframe(
                disp_dt[[
                    "symbol",
                    "issuer",
                    "charter_type",
                    "regulator",
                    "Circulating ($B)",
                    "Issued QoQ ($B)",
                    "Redeemed QoQ ($B)",
                    "QoQ Growth (%)",
                    "YoY Growth (%)",
                ]],
                use_container_width=True,
                hide_index=True,
            )


# ==========================================
# TAB 4: BROKERED DEPOSIT TARGETS (DUAL-PERSPECTIVE SCREENER)
# ==========================================
with tab4:
    st.markdown(
        f'<div class="sla-section-title">{ICON_TARGET}Brokered &amp; Reciprocal Deposit Market Screener (Dual-Perspective)</div>',
        unsafe_allow_html=True,
    )

    bd_mode = st.radio(
        "Market Perspective",
        [
            "Funding Demand (Banks Needing Brokered Deposits)",
            "Excess Liquidity (Surplus Banks Active in Brokered / Reciprocal)",
        ],
        horizontal=True,
        key="t4_bd_mode",
    )
    is_demand = bd_mode.startswith("Funding Demand")

    if is_demand:
        st.caption(
            "Screens for loaned-up or liquidity-constrained banks with active funding needs or near-term brokered rollover walls."
        )
    else:
        st.caption(
            "Screens for well-capitalized, deposit-surplus banks (low Loans/Deposits, high liquid assets) actively participating in reciprocal or brokered deposit networks."
        )

    # Filter Row 1: Core Commercial Filters
    bf1, bf2, bf3, bf4, bf5 = st.columns(5)
    with bf1:
        b_selected_q = st.selectbox("Reporting Quarter", quarters, index=0, key="t4_q")
    with bf2:
        b_min_assets = st.number_input(
            "Min Assets ($ Millions)", min_value=0, value=250, step=50, key="t4_min_a"
        )
    with bf3:
        b_max_assets = st.number_input(
            "Max Assets ($ Millions, 0 = No Cap)", min_value=0, value=25000 if is_demand else 0, step=500, key="t4_max_a"
        )
    with bf4:
        if is_demand:
            b_brok_range = st.slider(
                "Brokered / Total Deposits (%)",
                min_value=0.0,
                max_value=100.0,
                value=(0.0, 20.0),
                step=1.0,
                key="t4_brok_rng",
            )
        else:
            b_min_liq = st.slider(
                "Min Liquid Assets / Assets (%)",
                min_value=0,
                max_value=60,
                value=20,
                step=5,
                key="t4_min_liq",
            )
    with bf5:
        if is_demand:
            b_ltd_thresh = st.slider(
                "Min Loans-to-Deposits (%)",
                min_value=0,
                max_value=130,
                value=85,
                step=5,
                key="t4_ltd_min",
            )
        else:
            b_ltd_thresh = st.slider(
                "Max Loans-to-Deposits (%)",
                min_value=20,
                max_value=100,
                value=70,
                step=5,
                key="t4_ltd_max",
            )

    # Filter Row 2: Regulatory Eligibility, Credit Guardrail, State & Ranking
    bf6, bf7, bf8, bf9 = st.columns(4)
    with bf6:
        b_pca_gate = st.selectbox(
            "FDIC Sec. 29 Eligibility Gate",
            [
                "Well-Capitalized Only (Tier 1 Lev ≥ 5.0%)",
                "Include Adequately Cap / Waiver (≥ 4.0%)",
                "All Institutions (No PCA Filter)",
            ],
            index=0,
            key="t4_pca",
        )
    with bf7:
        b_max_texas = st.slider(
            "Max Texas Ratio Guardrail (%)",
            min_value=10,
            max_value=200,
            value=50,
            step=5,
            key="t4_max_tx",
        )
    with bf8:
        b_state = st.selectbox(
            "State Filter", ["All States"] + states_list, index=0, key="t4_state"
        )
    with bf9:
        if is_demand:
            b_sort = st.selectbox(
                "Rank Targets By",
                [
                    "Loans-to-Deposits (%) (High)",
                    "Brokered Maturing ≤1Y ($M) (High)",
                    "Funding Gap: Loans - Dep ($M) (High)",
                    "Cost of Deposits (%) (High)",
                    "FHLB / Assets (%) (High)",
                    "Brokered / Deposits (%) (High)",
                ],
                index=0,
                key="t4_sort_dem",
            )
        else:
            b_sort = st.selectbox(
                "Rank Surplus Banks By",
                [
                    "Total Reciprocal ($M) (High)",
                    "Brokered ($M) (High)",
                    "Liquid / Assets (%) (High)",
                    "Loans-to-Deposits (%) (Low)",
                    "Deposits ($M) (High)",
                ],
                index=0,
                key="t4_sort_sup",
            )

    # Backwards-compatible SQL expressions
    brok_1yr_sql = safe_col_sql(
        avail_cols, "brokered_mat_le_1yr", "ROUND(m.brokered_mat_le_1yr / 1000.0, 1)", "NULL"
    )
    recip_m_sql = safe_col_sql(
        avail_cols, "reciprocal_deposits", "ROUND(m.reciprocal_deposits / 1000.0, 1)", "NULL"
    )
    brecip_m_sql = safe_col_sql(
        avail_cols, "brokered_reciprocal_deposits", "ROUND(m.brokered_reciprocal_deposits / 1000.0, 1)", "NULL"
    )
    recip_pct_sql = safe_col_sql(
        avail_cols, "reciprocal_to_deposits", "ROUND(m.reciprocal_to_deposits * 100, 1)", "NULL"
    )
    cod_sql = safe_col_sql(
        avail_cols, "cost_of_deposits", "ROUND(m.cost_of_deposits * 100, 2)", "NULL"
    )
    dep_yoy_sql = safe_col_sql(
        avail_cols, "deposit_growth_yoy", "ROUND(m.deposit_growth_yoy * 100, 1)", "NULL"
    )
    fhlb_t4_sql = safe_col_sql(
        avail_cols, "fhlb_to_assets", "ROUND(m.fhlb_to_assets * 100, 1)", "NULL"
    )
    unrl_t4_sql = safe_col_sql(
        avail_cols,
        "unrealized_gl_to_cet1",
        "ROUND(m.unrealized_gl_to_cet1 * 100, 1)",
        "ROUND(((m.afs_unrealized_gl + m.htm_unrealized_gl) / NULLIF(COALESCE(NULLIF(m.cet1_capital, 0), m.tier1_capital), 0)) * 100, 1)",
    )
    gap_sql = safe_col_sql(
        avail_cols,
        "funding_gap",
        "ROUND(m.funding_gap / 1000.0, 1)",
        "ROUND((m.total_loans - m.total_deposits) / 1000.0, 1)",
    )

    if is_demand:
        b_order_map = {
            "Loans-to-Deposits (%) (High)": "m.loans_to_deposits DESC",
            "Brokered Maturing ≤1Y ($M) (High)": (
                "m.brokered_mat_le_1yr DESC"
                if "brokered_mat_le_1yr" in avail_cols
                else "m.brokered_deposits DESC"
            ),
            "Funding Gap: Loans - Dep ($M) (High)": "(m.total_loans - m.total_deposits) DESC",
            "Cost of Deposits (%) (High)": (
                "m.cost_of_deposits DESC"
                if "cost_of_deposits" in avail_cols
                else "m.loans_to_deposits DESC"
            ),
            "FHLB / Assets (%) (High)": (
                "m.fhlb_to_assets DESC"
                if "fhlb_to_assets" in avail_cols
                else "m.loans_to_deposits DESC"
            ),
            "Brokered / Deposits (%) (High)": "m.brokered_ratio DESC",
        }
        where_clauses = [
            "m.report_date = ?",
            "(m.total_assets / 1000.0) >= ?",
            "COALESCE(m.brokered_ratio * 100.0, 0.0) BETWEEN ? AND ?",
            "COALESCE(m.loans_to_deposits * 100.0, 0.0) >= ?",
            "COALESCE(m.texas_ratio * 100.0, 0.0) <= ?",
        ]
        params = [
            b_selected_q,
            b_min_assets,
            b_brok_range[0],
            b_brok_range[1],
            b_ltd_thresh,
            b_max_texas,
        ]
    else:
        b_order_map = {
            "Total Reciprocal ($M) (High)": (
                "m.reciprocal_deposits DESC"
                if "reciprocal_deposits" in avail_cols
                else "m.brokered_deposits DESC"
            ),
            "Brokered ($M) (High)": "m.brokered_deposits DESC",
            "Liquid / Assets (%) (High)": "m.liquid_assets_ratio DESC",
            "Loans-to-Deposits (%) (Low)": "m.loans_to_deposits ASC",
            "Deposits ($M) (High)": "m.total_deposits DESC",
        }
        recip_active_cond = (
            "(COALESCE(m.reciprocal_deposits, 0) > 0 OR COALESCE(m.brokered_deposits, 0) > 0)"
            if "reciprocal_deposits" in avail_cols
            else "COALESCE(m.brokered_deposits, 0) > 0"
        )
        where_clauses = [
            "m.report_date = ?",
            "(m.total_assets / 1000.0) >= ?",
            "COALESCE(m.liquid_assets_ratio * 100.0, 0.0) >= ?",
            "COALESCE(m.loans_to_deposits * 100.0, 999.0) <= ?",
            "COALESCE(m.texas_ratio * 100.0, 0.0) <= ?",
            recip_active_cond,
        ]
        params = [
            b_selected_q,
            b_min_assets,
            b_min_liq,
            b_ltd_thresh,
            b_max_texas,
        ]

    if b_max_assets > 0:
        where_clauses.append("(m.total_assets / 1000.0) <= ?")
        params.append(b_max_assets)

    if b_pca_gate.startswith("Well-Capitalized"):
        where_clauses.append("COALESCE(m.tier1_leverage_ratio, 0.0) >= 0.05")
    elif b_pca_gate.startswith("Include Adequately"):
        where_clauses.append("COALESCE(m.tier1_leverage_ratio, 0.0) >= 0.04")

    if b_state != "All States":
        where_clauses.append("b.state = ?")
        params.append(b_state)

    where_sql = " AND ".join(where_clauses)
    b_sql = f"""
        SELECT b.cert_number AS "FDIC Cert",
               b.bank_name AS "Bank Name",
               b.state AS "State",
               ROUND(m.total_assets / 1000.0, 1) AS "Assets ($M)",
               ROUND(m.total_deposits / 1000.0, 1) AS "Deposits ($M)",
               ROUND(m.loans_to_deposits * 100, 1) AS "Loans / Dep (%)",
               {gap_sql} AS "Funding Gap ($M)",
               ROUND(m.brokered_deposits / 1000.0, 1) AS "Brokered ($M)",
               ROUND(m.brokered_ratio * 100, 1) AS "Brokered / Dep (%)",
               {brok_1yr_sql} AS "Brok. Mat ≤1Y ($M)",
               {recip_m_sql} AS "Total Reciprocal ($M)",
               {brecip_m_sql} AS "Brokered Recip ($M)",
               {recip_pct_sql} AS "Reciprocal / Dep (%)",
               {cod_sql} AS "Cost of Dep (%)",
               {dep_yoy_sql} AS "Dep Growth YoY (%)",
               {fhlb_t4_sql} AS "FHLB / Assets (%)",
               ROUND(m.liquid_assets_ratio * 100, 1) AS "Liquid / Assets (%)",
               ROUND(m.tier1_leverage_ratio * 100, 2) AS "Tier 1 Lev (%)",
               ROUND(m.texas_ratio * 100, 1) AS "Texas Ratio (%)",
               ROUND(m.cre_to_tier1_plus_acl * 100, 0) AS "CRE / Cap (%)",
               {unrl_t4_sql} AS "Unrl G/L / CET1 (%)"
        FROM quarterly_metrics m
        JOIN banks b ON m.rssd_id = b.rssd_id
        WHERE {where_sql}
        ORDER BY {b_order_map[b_sort]}
        LIMIT 300
    """
    broker_df = run_query(b_sql, tuple(params))

    # KPI Summary Strip
    bk1, bk2, bk3, bk4 = st.columns(4)
    bk1.metric(
        "Qualified Target Banks" if is_demand else "Qualified Surplus Banks",
        f"{len(broker_df):,}",
    )
    if not broker_df.empty:
        tot_brok = broker_df["Brokered ($M)"].sum() / 1000.0
        if is_demand:
            pos_gap = broker_df["Funding Gap ($M)"].clip(lower=0).sum() / 1000.0
            mat_1yr = (
                broker_df["Brok. Mat ≤1Y ($M)"].dropna().sum() / 1000.0
                if "Brok. Mat ≤1Y ($M)" in broker_df.columns
                else 0.0
            )
            bk2.metric("Combined Positive Funding Gap", f"${pos_gap:,.2f} B")
            bk3.metric("Total Existing Brokered Dep.", f"${tot_brok:,.2f} B")
            bk4.metric(
                "Brokered Maturing ≤1 Year",
                f"${mat_1yr:,.2f} B" if "brokered_mat_le_1yr" in avail_cols else "Rebuild DB",
            )
        else:
            tot_dep = broker_df["Deposits ($M)"].sum() / 1000.0
            tot_recip = broker_df["Total Reciprocal ($M)"].dropna().sum() / 1000.0
            med_liq = broker_df["Liquid / Assets (%)"].median()
            bk2.metric("Combined Deposit Pool", f"${tot_dep:,.2f} B")
            bk3.metric("Total Reciprocal Deposits", f"${tot_recip:,.2f} B")
            bk4.metric("Median Liquid / Assets", f"{med_liq:.1f}%")

    if is_demand:
        display_cols = [
            "FDIC Cert", "Bank Name", "State", "Assets ($M)", "Loans / Dep (%)",
            "Funding Gap ($M)", "Brokered ($M)", "Brokered / Dep (%)",
            "Brok. Mat ≤1Y ($M)", "Brokered Recip ($M)", "Cost of Dep (%)",
            "Dep Growth YoY (%)", "FHLB / Assets (%)", "Liquid / Assets (%)",
            "Tier 1 Lev (%)", "Texas Ratio (%)", "CRE / Cap (%)", "Unrl G/L / CET1 (%)",
        ]
    else:
        display_cols = [
            "FDIC Cert", "Bank Name", "State", "Assets ($M)", "Deposits ($M)",
            "Loans / Dep (%)", "Liquid / Assets (%)", "Total Reciprocal ($M)",
            "Reciprocal / Dep (%)", "Brokered Recip ($M)", "Brokered ($M)",
            "Brokered / Dep (%)", "Cost of Dep (%)", "FHLB / Assets (%)",
            "Tier 1 Lev (%)", "Texas Ratio (%)",
        ]

    disp_broker_df = broker_df[display_cols].copy()

    def style_broker_targets(df):
        NORMAL = (
            "background-color: #F4F7FA; color: #1A1A1A; font-family: 'Inter',"
            " sans-serif; font-weight: 600;"
        )
        STRONG_TARGET = (
            "background-color: #DCFCE7; color: #166534; font-family: 'Inter',"
            " sans-serif; font-weight: 700;"
        )
        ACTIVE_BUYER = (
            "background-color: #DBEAFE; color: #1E40AF; font-family: 'Inter',"
            " sans-serif; font-weight: 700;"
        )
        MODERATE = (
            "background-color: #FEF3C7; color: #C2410C; font-family: 'Inter',"
            " sans-serif; font-weight: 700;"
        )
        SEVERE = (
            "background-color: #FEE2E2; color: #B91C1C; font-family: 'Inter',"
            " sans-serif; font-weight: 700;"
        )

        styles = pd.DataFrame(NORMAL, index=df.index, columns=df.columns)

        if is_demand:
            if "Loans / Dep (%)" in df.columns:
                v = pd.to_numeric(df["Loans / Dep (%)"], errors="coerce")
                styles.loc[v >= 90.0, "Loans / Dep (%)"] = ACTIVE_BUYER
                styles.loc[v >= 100.0, "Loans / Dep (%)"] = STRONG_TARGET

            if "Brokered / Dep (%)" in df.columns:
                v = pd.to_numeric(df["Brokered / Dep (%)"], errors="coerce")
                styles.loc[(v >= 1.0) & (v <= 15.0), "Brokered / Dep (%)"] = STRONG_TARGET
                styles.loc[v > 20.0, "Brokered / Dep (%)"] = MODERATE

            if "Brok. Mat ≤1Y ($M)" in df.columns:
                v = pd.to_numeric(df["Brok. Mat ≤1Y ($M)"], errors="coerce")
                styles.loc[v >= 25.0, "Brok. Mat ≤1Y ($M)"] = ACTIVE_BUYER
                styles.loc[v >= 100.0, "Brok. Mat ≤1Y ($M)"] = STRONG_TARGET

            if "FHLB / Assets (%)" in df.columns:
                v = pd.to_numeric(df["FHLB / Assets (%)"], errors="coerce")
                styles.loc[(v >= 10.0) & (v <= 20.0), "FHLB / Assets (%)"] = ACTIVE_BUYER
                styles.loc[v > 20.0, "FHLB / Assets (%)"] = MODERATE

            if "Liquid / Assets (%)" in df.columns:
                v = pd.to_numeric(df["Liquid / Assets (%)"], errors="coerce")
                styles.loc[v < 12.0, "Liquid / Assets (%)"] = ACTIVE_BUYER
        else:
            if "Loans / Dep (%)" in df.columns:
                v = pd.to_numeric(df["Loans / Dep (%)"], errors="coerce")
                styles.loc[v <= 60.0, "Loans / Dep (%)"] = STRONG_TARGET
            if "Liquid / Assets (%)" in df.columns:
                v = pd.to_numeric(df["Liquid / Assets (%)"], errors="coerce")
                styles.loc[v >= 30.0, "Liquid / Assets (%)"] = STRONG_TARGET
            if "Total Reciprocal ($M)" in df.columns:
                v = pd.to_numeric(df["Total Reciprocal ($M)"], errors="coerce")
                styles.loc[v > 0.0, "Total Reciprocal ($M)"] = ACTIVE_BUYER

        if "Tier 1 Lev (%)" in df.columns:
            v = pd.to_numeric(df["Tier 1 Lev (%)"], errors="coerce")
            styles.loc[v < 5.5, "Tier 1 Lev (%)"] = MODERATE
            styles.loc[v < 5.0, "Tier 1 Lev (%)"] = SEVERE

        if "Texas Ratio (%)" in df.columns:
            v = pd.to_numeric(df["Texas Ratio (%)"], errors="coerce")
            styles.loc[v > 50.0, "Texas Ratio (%)"] = MODERATE
            styles.loc[v > 100.0, "Texas Ratio (%)"] = SEVERE

        if "CRE / Cap (%)" in df.columns:
            v = pd.to_numeric(df["CRE / Cap (%)"], errors="coerce")
            styles.loc[v > 300.0, "CRE / Cap (%)"] = SEVERE

        if "Unrl G/L / CET1 (%)" in df.columns:
            v = pd.to_numeric(df["Unrl G/L / CET1 (%)"], errors="coerce")
            styles.loc[v < -25.0, "Unrl G/L / CET1 (%)"] = MODERATE
            styles.loc[v < -50.0, "Unrl G/L / CET1 (%)"] = SEVERE

        return styles

    fmt_map = {
        "Assets ($M)": "{:,.1f}",
        "Deposits ($M)": "{:,.1f}",
        "Loans / Dep (%)": "{:.1f}",
        "Funding Gap ($M)": "{:,.1f}",
        "Brokered ($M)": "{:,.1f}",
        "Brokered / Dep (%)": "{:.1f}",
        "Brok. Mat ≤1Y ($M)": "{:,.1f}",
        "Total Reciprocal ($M)": "{:,.1f}",
        "Brokered Recip ($M)": "{:,.1f}",
        "Reciprocal / Dep (%)": "{:.1f}",
        "Cost of Dep (%)": "{:.2f}",
        "Dep Growth YoY (%)": "{:.1f}",
        "FHLB / Assets (%)": "{:.1f}",
        "Liquid / Assets (%)": "{:.1f}",
        "Tier 1 Lev (%)": "{:.2f}",
        "Texas Ratio (%)": "{:.1f}",
        "CRE / Cap (%)": "{:.0f}",
        "Unrl G/L / CET1 (%)": "{:.1f}",
    }
    active_fmt = {k: v for k, v in fmt_map.items() if k in disp_broker_df.columns}

    if not disp_broker_df.empty:
        styled_broker = disp_broker_df.style.apply(
            style_broker_targets, axis=None
        ).format(active_fmt, na_rep="—")
        st.dataframe(styled_broker, use_container_width=True, hide_index=True)

        csv_bytes = disp_broker_df.to_csv(index=False).encode("utf-8")
        prefix = "brokered_demand_targets" if is_demand else "excess_liquidity_placers"
        st.download_button(
            label="Download Filtered Deposit Screener Results (CSV)",
            data=csv_bytes,
            file_name=f"{prefix}_{b_selected_q}.csv",
            mime="text/csv",
        )
    else:
        st.info("No banks match the current brokered deposit filters.")

    with st.expander("📖 Deposit Market Glossary & Dual-Perspective Guide", expanded=False):
        st.markdown(
            """
            Use this reference to interpret how each Call Report data element distinguishes **Funding Demand**
            *(banks needing wholesale or brokered funding)* from **Excess Liquidity / Active Placers**
            *(deposit-rich banks active in reciprocal or brokered networks)*.

            | Data Element | Definition & Call Report Source | Funding Demand Signal *(Needs Deposits)* | Excess Liquidity Signal *(Surplus / Active Placer)* |
            | :--- | :--- | :--- | :--- |
            | **Assets ($M) & Deposits ($M)** | Total consolidated balance sheet assets (`RCFD2170`/`RCON2170`) and total domestic + foreign deposits (`RCON2200` + `RCFN2200`). | Establishes ticket size and funding scale; rapid deposit shrinkage signals urgent replacement needs. | Identifies large deposit pools capable of deploying meaningful surplus liquidity into networks. |
            | **Loans / Dep (%)** | `Total Loans / Total Deposits`. Measures how heavily the loan book consumes core deposit funding. | **High (≥ 85%–100%+):** "Loaned-up" balance sheet; bank must raise brokered or wholesale funds to support lending. | **Low (≤ 70%):** Structural deposit surplus; bank has excess funding capacity beyond its local loan demand. |
            | **Liquid / Assets (%)** | `(Cash + Due From Banks + Securities) / Total Assets`. Measures on-balance-sheet liquidity cushion. | **Low (≤ 12%–15%):** Thin liquidity buffer; bank has little room to absorb outflows without raising brokered CDs. | **High (≥ 20%+):** Ample cash and marketable securities confirming genuine excess liquidity. |
            | **Brokered ($M) & Brokered / Dep (%)** | Total brokered deposits (`RCON2365`, Schedule RC-E Memo 1.b) and share of total deposits. | **High (≥ 10%–15%+):** Active reliance on third-party wholesale funding to bridge deposit gaps. | **> $0 alongside low L/D:** Confirms the bank has operational onboarding and active brokered/network rails in place. |
            | **Brok. Mat ≤1Y ($M)** | Brokered deposits with remaining maturity of 1 year or less (Schedule RC-E Memo 1.d.(1) `RCONHK06` + 1.d.(3) `RCONK220`). | **High:** Near-term **rollover wall**; bank must continuously refinance maturing brokered CDs or replace them. | *Secondary:* Less relevant for surplus banks unless evaluating short-term sweep turnover. |
            | **Total Reciprocal ($M) & Reciprocal / Dep (%)** | All deposits received via reciprocal placement networks like IntraFi ICS/CDARS (`RCONJH83`, Schedule RC-E Memo 1.g). | **High alongside high L/D:** Bank is using reciprocal networks defensively to retain large uninsured depositors. | **High alongside low L/D:** Strongest indicator of an active network participant managing large-balance deposit flows. |
            | **Brokered Recip ($M)** | Reciprocal deposits that fail the statutory safe harbor and count as brokered (`RCONG803`, Schedule RC-O Item 9). | **> $0:** Indicates the bank breached its reciprocal cap or lost safe-harbor status (e.g., PCA or CAMELS downgrade). *(Note: Starting Q3 2026, FFIEC made public RC-O Item 9 data confidential to protect nonpublic ratings.)* | **= $0:** Confirms the bank operates cleanly within its statutory safe-harbor cap as a well-rated agent institution. |
            | **FHLB / Assets (%)** | Federal Home Loan Bank advances (Schedule RC-M Item 5.a) as a share of total assets. | **High (≥ 15%–20%):** Heavy reliance on collateralized wholesale borrowing; bank is likely hunting for alternative deposit funding. | **Low (≤ 5%):** Confirms the bank is organically deposit-funded and not reliant on borrowed liquidity. |
            | **Cost of Dep (%)** | Annualized deposit interest expense divided by total deposits (Schedule RI Item 2.a). | **Elevated vs. peers:** Bank is paying up defensively to attract or retain rate-sensitive funding. | **Low to moderate:** Signals a sticky, low-cost deposit franchise with room to earn a spread deploying excess funds. |
            | **Tier 1 Lev (%)** | `Tier 1 Capital / Average Total Assets` (Prompt Corrective Action statutory leverage ratio). | **Near or < 5.0%:** Approaching the Well-Capitalized floor; dropping below 5.0% triggers FDIC Section 29 restrictions on accepting or rolling over brokered deposits. | **≥ 5.0% (Required):** Confirms Well-Capitalized status, ensuring full eligibility for reciprocal safe harbors and unobstructed network participation. |
            """
        )


# ==========================================
# TAB 5: INTERNATIONAL PAYMENTS, TRADE FINANCE & CORRESPONDENT BANKING
# ==========================================
with tab5:
    st.markdown(
        f'<div class="sla-section-title">{ICON_GLOBE}International Payments, Trade Finance &amp; Correspondent Banking</div>',
        unsafe_allow_html=True,
    )
    st.caption(
        "Triangulates FFIEC Call Report data across 4 pillars: Trade Finance (Schedule RC-L), "
        "Cross-Border Corporate & Sovereign Lending (Schedule RC-C), Correspondent Nostro/Vostro & "
        "Foreign Offices (Schedules RC, RC-A, RC-E), and Annual Retail Remittances (Schedule RC-M)."
    )

    t5_c1, t5_c2, t5_c3, t5_c4 = st.columns(4)
    with t5_c1:
        t5_q = st.selectbox("Reporting Quarter", quarters, index=0, key="t5_q")
    with t5_c2:
        t5_tier = st.selectbox(
            "Asset Tier",
            [
                "All Tiers",
                "Large / G-SIB (>$100B)",
                "Regional ($10B-$100B)",
                "Community (<$10B)",
            ],
            index=0,
            key="t5_tier",
        )
    with t5_c3:
        t5_min_intl_m = st.number_input(
            "Min Trade LC or Intl Exposure ($M)", min_value=0, value=10, step=10, key="t5_min"
        )
    with t5_c4:
        t5_sort = st.selectbox(
            "Rank Banks By",
            [
                "Total Trade LCs ($M)",
                "Commercial LCs ($M)",
                "Foreign C&I + Govt Loans ($M)",
                "Foreign Office Deposits ($M)",
                "Vostro Deposits ($M)",
                "Annual Remittances ($M)",
                "Trade LC / Total Loans (%)",
            ],
            index=0,
            key="t5_sort",
        )

    t5_sort_map = {
        "Total Trade LCs ($M)": '"Total Trade LCs ($M)" DESC',
        "Commercial LCs ($M)": '"Comm LCs ($M)" DESC',
        "Foreign C&I + Govt Loans ($M)": '"Intl Loans ($M)" DESC',
        "Foreign Office Deposits ($M)": '"Fgn Office Dep ($M)" DESC',
        "Vostro Deposits ($M)": '"Vostro Dep ($M)" DESC',
        "Annual Remittances ($M)": '"Remit Value ($M)" DESC',
        "Trade LC / Total Loans (%)": '"Trade LC / Loans (%)" DESC',
    }

    t5_tier_clause = ""
    t5_params = [t5_q, t5_min_intl_m]
    if t5_tier != "All Tiers" and "asset_tier" in avail_cols:
        t5_tier_clause = "AND m.asset_tier = ?"
        t5_params.append(t5_tier)

    c_comm_lc = safe_col_sql(avail_cols, "comm_lc", "ROUND(m.comm_lc / 1000.0, 1)", "NULL")
    c_tot_lc = safe_col_sql(avail_cols, "total_trade_lc", "ROUND(m.total_trade_lc / 1000.0, 1)", "NULL")
    c_lc_pct = safe_col_sql(avail_cols, "trade_lc_to_loans", "ROUND(m.trade_lc_to_loans * 100, 2)", "NULL")
    c_intl_ln = safe_col_sql(avail_cols, "total_intl_loans", "ROUND(m.total_intl_loans / 1000.0, 1)", "NULL")
    c_fgn_dep = safe_col_sql(avail_cols, "fgn_office_deposits", "ROUND(m.fgn_office_deposits / 1000.0, 1)", "NULL")
    c_fgn_pct = safe_col_sql(avail_cols, "fgn_deposits_to_total", "ROUND(m.fgn_deposits_to_total * 100, 2)", "NULL")
    c_vostro = safe_col_sql(avail_cols, "total_vostro_deposits", "ROUND(m.total_vostro_deposits / 1000.0, 1)", "NULL")
    c_vostro_pct = safe_col_sql(avail_cols, "vostro_to_deposits", "ROUND(m.vostro_to_deposits * 100, 2)", "NULL")
    c_nostro = safe_col_sql(avail_cols, "due_from_fgn_banks", "ROUND(m.due_from_fgn_banks / 1000.0, 1)", "NULL")
    c_remit_v = safe_col_sql(avail_cols, "intl_remit_value_latest", "ROUND(m.intl_remit_value_latest / 1000.0, 1)", "NULL")
    c_remit_n = safe_col_sql(avail_cols, "intl_remit_count_latest", "m.intl_remit_count_latest", "NULL")

    w_tot_lc = safe_col_sql(avail_cols, "total_trade_lc", "COALESCE(m.total_trade_lc, 0)", "0")
    w_intl_ln = safe_col_sql(avail_cols, "total_intl_loans", "COALESCE(m.total_intl_loans, 0)", "0")
    w_fgn_dep = safe_col_sql(avail_cols, "fgn_office_deposits", "COALESCE(m.fgn_office_deposits, 0)", "0")
    w_vostro = safe_col_sql(avail_cols, "total_vostro_deposits", "COALESCE(m.total_vostro_deposits, 0)", "0")
    w_remit = safe_col_sql(avail_cols, "intl_remit_value_latest", "COALESCE(m.intl_remit_value_latest, 0)", "0")

    t5_sql = f"""
        SELECT
            m.rssd_id AS "_rssd_id",
            b.cert_number AS "FDIC Cert",
            b.bank_name AS "Bank Name",
            b.state AS "State",
            ROUND(m.total_assets / 1000.0, 1) AS "Assets ($M)",
            {c_comm_lc} AS "Comm LCs ($M)",
            {c_tot_lc} AS "Total Trade LCs ($M)",
            {c_lc_pct} AS "Trade LC / Loans (%)",
            {c_intl_ln} AS "Intl Loans ($M)",
            {c_fgn_dep} AS "Fgn Office Dep ($M)",
            {c_fgn_pct} AS "Fgn Dep (%)",
            {c_vostro} AS "Vostro Dep ($M)",
            {c_vostro_pct} AS "Vostro (%)",
            {c_nostro} AS "Nostro ($M)",
            {c_remit_v} AS "Remit Value ($M)",
            {c_remit_n} AS "Remit Count"
        FROM quarterly_metrics m
        JOIN banks b ON m.rssd_id = b.rssd_id
        WHERE m.report_date = ?
          AND ({w_tot_lc} + {w_intl_ln} + {w_fgn_dep} + {w_vostro} + {w_remit}) / 1000.0 >= ?
          {t5_tier_clause}
        ORDER BY {t5_sort_map[t5_sort]}
        LIMIT 200
    """
    intl_df = run_query(t5_sql, tuple(t5_params))

    if intl_df.empty:
        st.info(
            "No institutions match the selected international activity filters. "
            "Ensure `2_build_database.py` has been updated with the 4 international pillars and re-run."
        )
    else:
        # 1. Comma-formatted reporting quarter table
        t5_disp = intl_df.drop(columns=["_rssd_id"]).copy()
        t5_fmt = {
            "FDIC Cert": "{:.0f}",
            "Assets ($M)": "{:,.1f}",
            "Comm LCs ($M)": "{:,.1f}",
            "Total Trade LCs ($M)": "{:,.1f}",
            "Trade LC / Loans (%)": "{:,.2f}",
            "Intl Loans ($M)": "{:,.1f}",
            "Fgn Office Dep ($M)": "{:,.1f}",
            "Fgn Dep (%)": "{:,.2f}",
            "Vostro Dep ($M)": "{:,.1f}",
            "Vostro (%)": "{:,.2f}",
            "Nostro ($M)": "{:,.1f}",
            "Remit Value ($M)": "{:,.1f}",
            "Remit Count": "{:,.0f}",
        }
        st.dataframe(
            t5_disp.style.format(t5_fmt, na_rep="—"),
            use_container_width=True,
            hide_index=True,
        )

        # 2. Three Separate Bubble Charts by Asset Tier (G-SIB >=$100B, Regional >=$10B, Community <$10B)
        sc_df = intl_df.copy()
        sc_df["Cross-Border Funding (%)"] = (
            sc_df["Fgn Dep (%)"].fillna(0) + sc_df["Vostro (%)"].fillna(0)
        )
        sc_df = sc_df[
            (sc_df["Trade LC / Loans (%)"].fillna(0) > 0)
            | (sc_df["Cross-Border Funding (%)"] > 0)
        ]

        tier_buckets = [
            (
                "Large / G-SIB Banks (≥ $100B)",
                sc_df[sc_df["Assets ($M)"] >= 100000.0].head(50),
                PASTEL_PRIMARY_PALETTE[0],
            ),
            (
                "Regional Banks ($10B – $100B)",
                sc_df[(sc_df["Assets ($M)"] >= 10000.0) & (sc_df["Assets ($M)"] < 100000.0)].head(50),
                PASTEL_PRIMARY_PALETTE[3],
            ),
            (
                "Community Banks (< $10B)",
                sc_df[sc_df["Assets ($M)"] < 10000.0].head(50),
                PASTEL_PRIMARY_PALETTE[2],
            ),
        ]

        st.markdown("### Trade Finance Specialists vs. Cross-Border Clearing Hubs by Asset Tier")
        for tier_title, tier_df, tier_color in tier_buckets:
            if tier_df.empty:
                st.info(f"**{tier_title}:** No banks match the current international filters.")
            else:
                fig_tier_sc = px.scatter(
                    tier_df,
                    x="Trade LC / Loans (%)",
                    y="Cross-Border Funding (%)",
                    size="Assets ($M)",
                    hover_name="Bank Name",
                    hover_data={
                        "Assets ($M)": ":,.1f",
                        "Comm LCs ($M)": ":,.1f",
                        "Intl Loans ($M)": ":,.1f",
                        "Remit Value ($M)": ":,.1f",
                    },
                    color_discrete_sequence=[tier_color],
                    title=f"{tier_title} — Trade LC Intensity vs. Cross-Border Funding (%)",
                )
                st.plotly_chart(style_sla_chart(fig_tier_sc), use_container_width=True)

        # 3. 12-Quarter Single-Bank International Drilldown (ValueError-Safe)
        st.markdown("---")
        intl_df["_label"] = (
            intl_df["Bank Name"]
            + " ("
            + intl_df["State"].fillna("")
            + " - Cert #"
            + intl_df["FDIC Cert"].apply(lambda x: str(int(x)) if pd.notna(x) else "N/A")
            + ")"
        )
        t5_bank_opts = intl_df["_label"].tolist()
        t5_sel = st.selectbox(
            "12-Quarter International Drilldown — Select Bank",
            t5_bank_opts,
            key="t5_bank",
        )
        t5_rssd = int(intl_df.loc[intl_df["_label"] == t5_sel, "_rssd_id"].iloc[0])

        t5_hist = run_query(
            f"""
            SELECT report_date,
                   {safe_col_sql(avail_cols, "comm_lc", "comm_lc / 1000.0", "NULL")} AS comm_lc_m,
                   {safe_col_sql(avail_cols, "fin_standby_lc", "fin_standby_lc / 1000.0", "NULL")} AS fin_lc_m,
                   {safe_col_sql(avail_cols, "perf_standby_lc", "perf_standby_lc / 1000.0", "NULL")} AS perf_lc_m,
                   {safe_col_sql(avail_cols, "ci_loans_non_us", "ci_loans_non_us / 1000.0", "NULL")} AS ci_non_us_m,
                   {safe_col_sql(avail_cols, "loans_fgn_govt", "loans_fgn_govt / 1000.0", "NULL")} AS fgn_govt_m,
                   {safe_col_sql(avail_cols, "fgn_office_deposits", "fgn_office_deposits / 1000.0", "NULL")} AS fgn_dep_m,
                   {safe_col_sql(avail_cols, "total_vostro_deposits", "total_vostro_deposits / 1000.0", "NULL")} AS vostro_m,
                   {safe_col_sql(avail_cols, "due_from_fgn_banks", "due_from_fgn_banks / 1000.0", "NULL")} AS nostro_m
            FROM quarterly_metrics
            WHERE rssd_id = ?
            ORDER BY report_date ASC
            """,
            (t5_rssd,),
        )

        if not t5_hist.empty:
            # Force uniform float64 dtypes so all-NULL columns never trigger Plotly wide-form ValueError
            for col in t5_hist.columns:
                if col != "report_date":
                    t5_hist[col] = pd.to_numeric(t5_hist[col], errors="coerce").astype("float64")

            d1, d2 = st.columns(2)
            with d1:
                trade_map = {
                    "comm_lc_m": "Commercial LCs ($M)",
                    "fin_lc_m": "Financial Standby LCs ($M)",
                    "perf_lc_m": "Performance Standby LCs ($M)",
                    "ci_non_us_m": "Non-US C&I Loans ($M)",
                    "fgn_govt_m": "Foreign Govt Loans ($M)",
                }
                valid_trade = {k: v for k, v in trade_map.items() if not t5_hist[k].dropna().empty}
                if not valid_trade:
                    st.info("**Trade Finance & Cross-Border Lending ($M):** Not reported for this institution.")
                else:
                    df_t = t5_hist[["report_date"] + list(valid_trade.keys())].rename(columns=valid_trade)
                    fig_d1 = px.line(
                        df_t,
                        x="report_date",
                        y=list(valid_trade.values()),
                        markers=True,
                        color_discrete_sequence=PASTEL_PRIMARY_PALETTE,
                        title="Trade Finance & Cross-Border Lending ($ Millions)",
                        labels={"value": "$ Millions", "report_date": "Quarter", "variable": "Exposure"},
                    )
                    fig_d1.update_traces(line=dict(width=3), marker=dict(size=7))
                    st.plotly_chart(style_sla_chart(fig_d1), use_container_width=True)

            with d2:
                corr_map = {
                    "fgn_dep_m": "Foreign Office Deposits ($M)",
                    "vostro_m": "Vostro Deposits (Fgn Banks & Govts, $M)",
                    "nostro_m": "Nostro (Due From Fgn Banks, $M)",
                }
                valid_corr = {k: v for k, v in corr_map.items() if not t5_hist[k].dropna().empty}
                if not valid_corr:
                    st.info("**Correspondent Banking & Foreign Deposits ($M):** Not reported for this institution.")
                else:
                    df_c = t5_hist[["report_date"] + list(valid_corr.keys())].rename(columns=valid_corr)
                    fig_d2 = px.line(
                        df_c,
                        x="report_date",
                        y=list(valid_corr.values()),
                        markers=True,
                        color_discrete_sequence=PASTEL_PRIMARY_PALETTE,
                        title="Correspondent Banking & Foreign Deposits ($ Millions)",
                        labels={"value": "$ Millions", "report_date": "Quarter", "variable": "Balance"},
                    )
                    fig_d2.update_traces(line=dict(width=3), marker=dict(size=7))
                    st.plotly_chart(style_sla_chart(fig_d2), use_container_width=True)
# ==========================================
# BRANDED FOOTER
# ==========================================
st.markdown(
    """
    <div class="sla-footer">
        <span><strong>SHORT LINE ADVISORS</strong> &nbsp;|&nbsp; Bank Surveillance &amp; Modern Payment Rail Intelligence</span>
        <span>Source: FFIEC Central Data Repository &amp; Public Regulatory Disclosures</span>
    </div>
    """,
    unsafe_allow_html=True,
)
