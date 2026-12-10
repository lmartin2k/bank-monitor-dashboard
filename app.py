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
        "No data found in call_reports.db. Run 1_download_data.py and 2_build_database-v2.py first."
    )
    st.stop()

avail_cols = get_metrics_columns()
states_list = get_available_states()

tab1, tab2, tab3, tab4 = st.tabs([
    "TROUBLED BANK SCREENER",
    "SINGLE-BANK 12Q TRAJECTORY",
    "STABLECOINS & DEPOSIT TOKENS",
    "BROKERED DEPOSIT TARGETS",
])

# ==========================================
# TAB 1: TROUBLED BANK SCREENER
# ==========================================
with tab1:
    st.markdown(
        f'<div class="sla-section-title">{ICON_BANK}Regulatory Troubled-Bank &amp; Anomaly Distress Screener</div>',
        unsafe_allow_html=True,
    )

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
                "Texas Ratio (%) (High)",
                "Tier 1 Leverage (%) (Low)",
                "CRE / Cap (%) (High)",
                "Unrealized G/L / CET1 (Worst)",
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
    fhlb_sql = safe_col_sql(
        avail_cols, "fhlb_to_assets", "ROUND(m.fhlb_to_assets * 100, 1)", "NULL"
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
        "Texas Ratio (%) (High)": "m.texas_ratio DESC",
        "Tier 1 Leverage (%) (Low)": "m.tier1_leverage_ratio ASC",
        "CRE / Cap (%) (High)": "m.cre_to_tier1_plus_acl DESC",
        "Unrealized G/L / CET1 (Worst)": (
            "m.unrealized_gl_to_cet1 ASC"
            if "unrealized_gl_to_cet1" in avail_cols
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
               ROUND(m.cet1_ratio * 100, 2) AS "CET1 (%)",
               ROUND(m.uninsured_ratio * 100, 1) AS "Uninsured Dep (%)",
               {fhlb_sql} AS "FHLB / Assets (%)",
               ROUND(m.bank_z_score, 1) AS "Bank Z-Score",
               ROUND(m.altman_z_prime, 2) AS "Altman Z''",
               ROUND(m.z_hist_npl, 2) AS "12Q NPL Z",
               {scor_sql} AS "SCOR Proxy",
               ROUND(m.composite_camels_z, 2) AS "CAMELS Z",
               {camels_n_sql} AS "CAMELS N"
               
        FROM quarterly_metrics m
        JOIN banks b ON m.rssd_id = b.rssd_id
        WHERE m.report_date = ?
          AND (m.total_assets / 1000.0) >= ?
          AND COALESCE(m.composite_camels_z, -99) >= ?
          AND COALESCE(m.z_hist_npl, -99) >= ?
          {tier clause}
        ORDER BY {order_clause}
        LIMIT 250
    """
    watchlist_df = run_query(sql, tuple(t1_params))

    m1, m2, m3, m4 = st.columns(4)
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

        if "Texas Ratio (%)" in df.columns:
            v = pd.to_numeric(df["Texas Ratio (%)"], errors="coerce")
            styles.loc[v > 50.0, "Texas Ratio (%)"] = MODERATE
            styles.loc[v > 100.0, "Texas Ratio (%)"] = SEVERE

        if "Tier 1 Lev (%)" in df.columns:
            v = pd.to_numeric(df["Tier 1 Lev (%)"], errors="coerce")
            styles.loc[v < 5.0, "Tier 1 Lev (%)"] = MODERATE
            styles.loc[v < 4.0, "Tier 1 Lev (%)"] = SEVERE
            styles.loc[v <= 2.0, "Tier 1 Lev (%)"] = CRITICAL

        if "Noncurr / Assets (%)" in df.columns:
            v = pd.to_numeric(df["Noncurr / Assets (%)"], errors="coerce")
            styles.loc[v > 2.0, "Noncurr / Assets (%)"] = MODERATE
            styles.loc[v > 5.0, "Noncurr / Assets (%)"] = SEVERE

        if "CRE / Cap (%)" in df.columns:
            v = pd.to_numeric(df["CRE / Cap (%)"], errors="coerce")
            styles.loc[v > 300.0, "CRE / Cap (%)"] = SEVERE

        if "Unrl G/L / CET1 (%)" in df.columns:
            v = pd.to_numeric(df["Unrl G/L / CET1 (%)"], errors="coerce")
            styles.loc[v < -25.0, "Unrl G/L / CET1 (%)"] = MODERATE
            styles.loc[v < -50.0, "Unrl G/L / CET1 (%)"] = SEVERE

        if "CET1 (%)" in df.columns:
            v = pd.to_numeric(df["CET1 (%)"], errors="coerce")
            styles.loc[v < 7.0, "CET1 (%)"] = MODERATE
            styles.loc[v < 4.5, "CET1 (%)"] = SEVERE

        if "Uninsured Dep (%)" in df.columns:
            v = pd.to_numeric(df["Uninsured Dep (%)"], errors="coerce")
            styles.loc[v > 40.0, "Uninsured Dep (%)"] = MODERATE
            styles.loc[v > 50.0, "Uninsured Dep (%)"] = SEVERE

        if "FHLB / Assets (%)" in df.columns:
            v = pd.to_numeric(df["FHLB / Assets (%)"], errors="coerce")
            styles.loc[v > 15.0, "FHLB / Assets (%)"] = MODERATE
            styles.loc[v > 20.0, "FHLB / Assets (%)"] = SEVERE

        if "Bank Z-Score" in df.columns:
            v = pd.to_numeric(df["Bank Z-Score"], errors="coerce")
            styles.loc[v < 10.0, "Bank Z-Score"] = SEVERE

        if "Altman Z''" in df.columns:
            v = pd.to_numeric(df["Altman Z''"], errors="coerce")
            styles.loc[(v >= 1.10) & (v <= 2.60), "Altman Z''"] = MODERATE
            styles.loc[v < 1.10, "Altman Z''"] = SEVERE

        if "12Q NPL Z" in df.columns:
            v = pd.to_numeric(df["12Q NPL Z"], errors="coerce")
            styles.loc[v > 2.00, "12Q NPL Z"] = SEVERE

        if "SCOR Proxy" in df.columns:
            v = pd.to_numeric(df["SCOR Proxy"], errors="coerce")
            styles.loc[v >= 50.0, "SCOR Proxy"] = MODERATE
            styles.loc[v >= 75.0, "SCOR Proxy"] = SEVERE

        if "CAMELS Z" in df.columns:
            v = pd.to_numeric(df["CAMELS Z"], errors="coerce")
            styles.loc[v > 1.50, "CAMELS Z"] = MODERATE
            styles.loc[v > 2.00, "CAMELS Z"] = SEVERE
            
        if "CAMELS N" in df.columns:
            v = pd.to_numeric(df["CAMELS N"], errors="coerce")
            styles.loc[v < 6, "CAMELS N"] = MODERATE
            styles.loc[v < 4, "CAMELS N"] = SEVERE

        return styles

    styled_watchlist = watchlist_df.style.apply(
        style_threshold_cells, axis=None
    ).format(
        {
            "Assets ($M)": "{:,.1f}",
            "Texas Ratio (%)": "{:.1f}",
            "Tier 1 Lev (%)": "{:.2f}",
            "Noncurr / Assets (%)": "{:.2f}",
            "CRE / Cap (%)": "{:.0f}",
            "Unrl G/L / CET1 (%)": "{:.1f}",
            "CET1 (%)": "{:.2f}",
            "Uninsured Dep (%)": "{:.1f}",
            "FHLB / Assets (%)": "{:.1f}",
            "Bank Z-Score": "{:.1f}",
            "Altman Z''": "{:.2f}",
            "12Q NPL Z": "{:.2f}",
            "SCOR Proxy": "{:.1f}",
            "CAMELS Z": "{:.2f}",
            "CAMELS N": "{:.0f}/6",
        },
        na_rep="—",
    )

    st.dataframe(styled_watchlist, use_container_width=True, hide_index=True)
      
    with st.expander(
        "Metric Glossary, 5 Key Troubled-Bank Indicators & Screening Methodology"
    ):
        col_flow, col_gloss = st.columns([1.0, 1.35], gap="large")

        with col_flow:
            st.markdown(
                f"### {ICON_GEAR}Bank Failure Screening Process",
                unsafe_allow_html=True,
            )
            flow_img_path = find_asset([
                "bank_failure_screening_flow.png",
                "assets/bank_failure_screening_flow.png",
                "bank_failure_screening_flow.jpeg",
                "assets/bank_failure_screening_flow.jpeg",
                "bank_failure_screening_flow.jpg",
                "assets/bank_failure_screening_flow.jpg",
            ])
            if flow_img_path:
                st.image(
                    flow_img_path,
                    caption="Short Line Advisors — Regulatory Decision Flow (FFIEC Call Reports)",
                    use_container_width=True,
                )
            else:
                st.warning(
                    "Decision flow diagram 'bank_failure_screening_flow.jpeg' not found in root or assets/."
                )

        with col_gloss:
            st.markdown(
                f"### {ICON_GEAR}The 5 Core Regulatory Troubled-Bank Indicators",
                unsafe_allow_html=True,
            )
            st.markdown("""
1. **Texas Ratio (%):** `(Nonaccrual Loans + 90+ DPD + OREO) / (Tangible Equity + Allowance for Credit Losses)`. *Thresholds:* **> 50%** Watch; **> 100%** Severe failure risk.
2. **Tier 1 Leverage Ratio (%):** `Tier 1 Capital / Average Total Assets` (Schedule RC-R `7204`). *PCA Thresholds:* **< 5.0%** below Well Capitalized; **< 4.0%** Undercapitalized; **≤ 2.0%** Critically Undercapitalized.
3. **Noncurrent Assets / Total Assets (%):** `(Nonaccrual Loans + 90+ DPD + OREO) / Total Assets`. *Thresholds:* **> 2.0%** Watch; **> 5.0%** Severe asset quality deterioration.
4. **CRE Concentration (%):** `Total CRE Loans / (Tier 1 Capital + ACL)`. *Interagency FIL-104-2006 Guidance:* **> 300%** (especially when paired with **> 50%** 3-year CRE growth) triggers heightened supervisory scrutiny.
5. **Unrealized G/L vs. CET1 Capital (%):** `(AFS Unrealized G/L + HTM Unrealized G/L) / CET1 Capital` (negative = unrealized loss). *Thresholds:* **< -25%** Watch; **< -50%** Severe capital erosion; **< -100%** losses exceed CET1 equity buffer.

---

#### Additional Wholesale Funding & Academic Distress Indicators

* **FHLB / Assets (%):** Total Federal Home Loan Bank advances (Schedule RC-M Item 5.a) divided by Total Assets. *Thresholds:* **> 15%** Watch; **> 20%** Heavy wholesale funding reliance.
* **Uninsured Dep (%):** Estimated deposits above the $250,000 FDIC cap as a % of Total Deposits. *Thresholds:* **> 40%–50%** elevates run risk.
* **SCOR Proxy (`scor_proxy_score`):** 12-factor quarterly downgrade risk index (0–100) modeled on the FDIC's Statistical CAMELS Off-Site Rating (SCOR) inputs (Equity, Reserves, PD 30–89, PD 90+, Nonaccruals, OREO, Gross Charge-Offs, Provisions, Pretax Income, Volatile Liabilities, Liquid Assets, and Loans + Long-Term Securities >5Y). *Signal:* **≥ 50.0** Watch; **≥ 75.0** Severe downgrade risk.
* **CAMELS Z (`composite_camels_z`):** Equal-weighted peer-group Z-score across Capital (-), NPA (+), Texas Ratio (+), ROA (-), Liquidity (-), and Uninsured Deposits (+). *Signal:* **> +1.50** Watch; **> +2.00** Severe.
* **12Q NPL Z (`z_hist_npl`):** Standard deviations current NPLs sit above the bank's own trailing 12-quarter average. *Signal:* **> +2.00 SD**.
* **Bank Z-Score:** `(ROA + Equity/Assets) / StdDev(ROA)`. *Signal:* **< 10.0** indicates a thin earnings/capital shock buffer.
* **Altman Z'':** Modified 4-factor Altman score. *Signal:* **< 1.10** Distress Zone; **1.10–2.60** Grey Zone; **> 2.60** Safe Zone.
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
            col_name, title, y_label, color_hex, thresholds=(), info_msg=None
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

        # SUB-TAB 2: C — CAPITAL ADEQUACY & SOLVENCY SCORES
        with sub_c:
            r1c1, r1c2 = st.columns(2)
            with r1c1:
                plot_box(
                    "leverage_pct",
                    "Tier 1 Leverage Ratio (%) — PCA Thresholds",
                    "Tier 1 Leverage (%)",
                    PASTEL_PRIMARY_PALETTE[0],
                    [
                        (5.0, "5.0% Well Capitalized", "dash", SLATE_BLUE),
                        (4.0, "4.0% Undercapitalized", "dot", CHARCOAL),
                        (2.0, "2.0% Critically Undercap", "dot", "#B91C1C"),
                    ],
                )
            with r1c2:
                if hist["cet1_pct"].dropna().empty:
                    st.info("**CET1 vs. Adjusted CET1 Ratio:** Not reported (CBLR community bank).")
                else:
                    cap_comp = hist.rename(columns={
                        "cet1_pct": "Reported CET1 (%)",
                        "adj_cet1_pct": "Adjusted CET1 incl. Unrl G/L (%)",
                    })
                    y_cols = ["Reported CET1 (%)"]
                    if not hist["adj_cet1_pct"].dropna().empty:
                        y_cols.append("Adjusted CET1 incl. Unrl G/L (%)")
                    fig_cap = px.line(
                        cap_comp,
                        x="report_date",
                        y=y_cols,
                        markers=True,
                        color_discrete_sequence=[PASTEL_PRIMARY_PALETTE[0], PASTEL_PRIMARY_PALETTE[1]],
                        title="Reported CET1 vs. Unrealized-Loss Adjusted CET1 (%)",
                        labels={"value": "CET1 (%)", "report_date": "Quarter", "variable": "Measure"},
                    )
                    fig_cap.add_hline(y=7.0, line_dash="dash", line_color=SLATE_BLUE, annotation_text="7.0% Buffer")
                    fig_cap.add_hline(y=4.5, line_dash="dot", line_color=CHARCOAL, annotation_text="4.5% Undercap")
                    fig_cap.update_traces(line=dict(width=3), marker=dict(size=7))
                    st.plotly_chart(style_sla_chart(fig_cap), use_container_width=True)

            r2c1, r2c2 = st.columns(2)
            with r2c1:
                plot_box(
                    "total_rbc_pct",
                    "Total Risk-Based Capital Ratio (%)",
                    "Total RBC (%)",
                    PASTEL_PRIMARY_PALETTE[4],
                    [
                        (10.0, "10.0% Well Capitalized", "dash", SLATE_BLUE),
                        (8.0, "8.0% Adequately Capitalized", "dot", CHARCOAL),
                    ],
                )
            with r2c2:
                plot_box(
                    "scor_proxy",
                    "FDIC SCOR Proxy — 12-Factor Downgrade Risk Index (0–100)",
                    "SCOR Proxy",
                    PASTEL_PRIMARY_PALETTE[1],
                    [
                        (50.0, "50.0 Watch Threshold", "dash", SLATE_BLUE),
                        (75.0, "75.0 High Downgrade Risk", "dot", "#B91C1C"),
                    ],
                )

            r3c1, r3c2 = st.columns(2)
            with r3c1:
                plot_box(
                    "composite_camels_z",
                    "Composite CAMELS Z-Score (Peer Multi-Factor)",
                    "Composite Z",
                    PASTEL_PRIMARY_PALETTE[0],
                    [
                        (1.50, "+1.50 Severe Outlier", "dash", SLATE_BLUE),
                        (2.00, "+2.00 Acute Distress", "dot", CHARCOAL),
                    ],
                )
            with r3c2:
                plot_box(
                    "bank_z_score",
                    "Bank Z-Score (Distance to Default)",
                    "Bank Z-Score",
                    PASTEL_PRIMARY_PALETTE[3],
                    [(10.0, "< 10.0 Thin Cushion", "dash", CHARCOAL)],
                )

            r4c1, r4c2 = st.columns(2)
            with r4c1:
                plot_box(
                    "altman_z_prime",
                    "Modified Altman Z''-Score",
                    "Altman Z''",
                    PASTEL_PRIMARY_PALETTE[2],
                    [
                        (2.60, "2.60 Safe Zone", "dash", SLATE_BLUE),
                        (1.10, "1.10 Distress Zone", "dot", CHARCOAL),
                    ],
                )
            with r4c2:
                plot_box(
                    "cet1_pct",
                    "Common Equity Tier 1 (CET1) Ratio (%)",
                    "CET1 (%)",
                    PASTEL_PRIMARY_PALETTE[4],
                    [
                        (7.0, "7.0% Conservation Buffer", "dash", SLATE_BLUE),
                        (4.5, "4.5% Undercapitalized", "dot", CHARCOAL),
                    ],
                )

        # SUB-TAB 3: A — ASSET QUALITY & CRE CONCENTRATIONS
        with sub_a:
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
                )
                             
            with cr1c2:
                plot_box(
                    "npa_pct",
                    "Noncurrent Assets / Total Assets (%)",
                    "Noncurrent / Assets (%)",
                    PASTEL_PRIMARY_PALETTE[2],
                    [
                        (2.0, "2.0% Stress", "dash", SLATE_BLUE),
                        (5.0, "5.0% Severe Distress", "dot", CHARCOAL),
                    ],
                )

            cr2c1, cr2c2 = st.columns(2)
            with cr2c1:
                plot_box(
                    "cre_pct",
                    "CRE Concentration / (Tier 1 + ACL) (%)",
                    "CRE / Cap (%)",
                    PASTEL_PRIMARY_PALETTE[3],
                    [(300.0, "300% FIL-104-2006 Guidance", "dash", CHARCOAL)],
                )
            with cr2c2:
                plot_box(
                    "cd_pct",
                    "Construction & Development (C&D) / (Tier 1 + ACL) (%)",
                    "C&D / Cap (%)",
                    PASTEL_PRIMARY_PALETTE[1],
                    [(100.0, "100% FIL-104-2006 C&D Screen", "dash", CHARCOAL)],
                )

            cr3c1, cr3c2 = st.columns(2)
            with cr3c1:
                plot_box(
                    "cre_3yr_growth_pct",
                    "3-Year (12Q) CRE Loan Growth (%)",
                    "3Y CRE Growth (%)",
                    PASTEL_PRIMARY_PALETTE[0],
                    [(50.0, "50% FIL-104-2006 Rapid Growth", "dash", CHARCOAL)],
                )
            with cr3c2:
                plot_box(
                    "nco_pct",
                    "Annualized Net Charge-Off Rate (% of Loans)",
                    "Net Charge-Offs (%)",
                    PASTEL_PRIMARY_PALETTE[1],
                    [(1.0, "1.0% Elevated Credit Loss", "dash", CHARCOAL)],
                )

            cr4c1, cr4c2 = st.columns(2)
            with cr4c1:
                plot_box(
                    "z_hist_npl",
                    "12-Quarter Rolling NPL Z-Score",
                    "Rolling Z (SD)",
                    PASTEL_PRIMARY_PALETTE[1],
                    [(2.00, "+2.00 SD Credit Break", "dash", CHARCOAL)],
                )
            with cr4c2:
                plot_box(
                    "acl_cov_pct",
                    "Allowance for Credit Losses (ACL) / NPLs (%)",
                    "ACL / NPL (%)",
                    PASTEL_PRIMARY_PALETTE[4],
                    [(100.0, "100% Full Reserve Coverage", "dash", SLATE_BLUE)],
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

            with cr5c2:
                plot_box(
                    "ndfi_cap_pct",
                    "NDFI Loans / (Tier 1 Capital + ACL) (%)",
                    "NDFI / Cap (%)",
                    PASTEL_PRIMARY_PALETTE[1],
                    [(100.0, "100% Capital Concentration", "dash", CHARCOAL)],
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


        # SUB-TAB 4: E — EARNINGS & EFFICIENCY
        with sub_e:
            e1c1, e1c2 = st.columns(2)
            with e1c1:
                plot_box(
                    "roa_pct",
                    "Annualized Return on Assets — ROA (%)",
                    "ROA (%)",
                    PASTEL_PRIMARY_PALETTE[3],
                    [
                        (1.0, "1.0% Strong CAMELS Benchmark", "dash", SLATE_BLUE),
                        (0.5, "0.5% Weak Earnings Watch", "dot", CHARCOAL),
                        (0.0, "0.0% Breakeven", "dot", "#B91C1C"),
                    ],
                )
            with e1c2:
                plot_box(
                    "nim_pct",
                    "Annualized Net Interest Margin — NIM (%)",
                    "NIM (%)",
                    PASTEL_PRIMARY_PALETTE[0],
                )

            e2c1, e2c2 = st.columns(2)
            with e2c1:
                plot_box(
                    "efficiency_pct",
                    "Efficiency Ratio (%) — Noninterest Expense / Total Revenue",
                    "Efficiency Ratio (%)",
                    PASTEL_PRIMARY_PALETTE[2],
                    [
                        (65.0, "65% Strong Benchmark", "dash", SLATE_BLUE),
                        (80.0, "80% Weak Operating Efficiency", "dot", "#B91C1C"),
                    ],
                )
            with e2c2:
                plot_box(
                    "cod_pct",
                    "Annualized Cost of Deposits (%)",
                    "Cost of Deposits (%)",
                    PASTEL_PRIMARY_PALETTE[1],
                )
            
            e3c1, e3c2 = st.columns(2)
            with e3c1:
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
                )
            with e3c2:
                plot_box(
                    "ppnr_pct",
                    "Pre-Provision Net Revenue — PPNR / Assets (%)",
                    "PPNR / Assets (%)",
                    PASTEL_PRIMARY_PALETTE[0],
                    [
                        (1.5, "1.5% Strong Core Earnings", "dash", SLATE_BLUE),
                        (0.75, "0.75% Thin Loss-Absorption Buffer", "dot", CHARCOAL),
                    ],
                )

            e4c1, e4c2 = st.columns(2)
            with e4c1:
                plot_box(
                    "fee_inc_pct",
                    "Fee Income Mix — Noninterest Income / Total Revenue (%)",
                    "Fee Income (%)",
                    PASTEL_PRIMARY_PALETTE[4],
                )
            with e4c2:
                plot_box(
                    "op_lev_pct",
                    "Operating Leverage YoY (Rev Growth - Exp Growth, %)",
                    "Operating Leverage (%)",
                    PASTEL_PRIMARY_PALETTE[2],
                    [(0.0, "0% Positive Leverage Line", "dash", CHARCOAL)],
                )
                

        # SUB-TAB 5: L — LIQUIDITY & FUNDING
        with sub_l:
            l1c1, l1c2 = st.columns(2)
            with l1c1:
                plot_box(
                    "uninsured_pct",
                    "Uninsured Deposit Ratio (%)",
                    "Uninsured (%)",
                    PASTEL_PRIMARY_PALETTE[4],
                    [
                        (40.0, "40% Elevated Fragility", "dash", SLATE_BLUE),
                        (50.0, "50% High Run Risk", "dot", CHARCOAL),
                    ],
                )
            with l1c2:
                plot_box(
                    "z_hist_uninsured_qoq",
                    "12Q Rolling Uninsured Deposit Growth Z-Score",
                    "Rolling Z (SD)",
                    PASTEL_PRIMARY_PALETTE[0],
                    [
                        (2.0, "+2.0 SD Inflow Spike", "dash", SLATE_BLUE),
                        (-2.0, "-2.0 SD Run Outflow", "dot", CHARCOAL),
                    ],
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
                )

            l3c1, l3c2 = st.columns(2)
            with l3c1:
                plot_box(
                    "brokered_pct",
                    "Brokered Deposits / Total Deposits (%)",
                    "Brokered (%)",
                    PASTEL_PRIMARY_PALETTE[2],
                    [(15.0, "15% Wholesale Reliance Watch", "dash", SLATE_BLUE)],
                )
            with l3c2:
                plot_box(
                    "fhlb_assets_pct",
                    "FHLB Advances / Total Assets (%)",
                    "FHLB / Assets (%)",
                    PASTEL_PRIMARY_PALETTE[1],
                    [
                        (15.0, "15% Elevated Wholesale Reliance", "dash", SLATE_BLUE),
                        (20.0, "20% Liquidity Strain Watch", "dot", CHARCOAL),
                    ],
                )

            l4c1, l4c2 = st.columns(2)
            with l4c1:
                plot_box(
                    "liquid_ratio_pct",
                    "Liquid Assets / Total Assets (%)",
                    "Liquid / Assets (%)",
                    PASTEL_PRIMARY_PALETTE[3],
                    [(12.0, "12% Thin Liquidity Watch", "dash", CHARCOAL)],
                )
            with l4c2:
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
                    
            plot_box(
                "nib_pct",
                "Non-Interest-Bearing (NIB) Deposits / Total Deposits (%)",
                "NIB / Deposits (%)",
                PASTEL_PRIMARY_PALETTE[0],
                [(20.0, "20% Core Deposit Franchise Benchmark", "dash", SLATE_BLUE)],
            )

        # SUB-TAB 6: S — SENSITIVITY TO MARKET RISK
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
                )

            s2c1, s2c2 = st.columns(2)
            with s2c1:
                plot_box(
                    "res_1_4_pct",
                    "1–4 Family Residential Mortgages (% of Total Assets)",
                    "% of Assets",
                    PASTEL_PRIMARY_PALETTE[3],
                )
            with s2c2:
                plot_box(
                    "rmbs_pct",
                    "Residential Mortgage-Backed Securities / RMBS (% of Assets)",
                    "% of Assets",
                    PASTEL_PRIMARY_PALETTE[2],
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
            "No stablecoin_metrics table found yet. Run 2_build_database-v2.py to populate it."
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
                "No Deposit Token records loaded yet. Re-run `2_build_database-v2.py` to pull FFIEC digital-rail bank charters or add `deposit_tokens_manual.csv`."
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
# TAB 4: BROKERED DEPOSIT TARGETS (DEPOSIT BROKER SCREENER)
# ==========================================
with tab4:
    st.markdown(
        f'<div class="sla-section-title">{ICON_TARGET}Brokered Deposit Sales Target Screener (Funding-Need &amp; Rollover Watchlist)</div>',
        unsafe_allow_html=True,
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
            "Max Assets ($ Millions, 0 = No Cap)", min_value=0, value=25000, step=500, key="t4_max_a"
        )
    with bf4:
        b_brok_range = st.slider(
            "Brokered / Total Deposits (%)",
            min_value=0.0,
            max_value=100.0,
            value=(0.0, 20.0),
            step=1.0,
            key="t4_brok_rng",
        )
    with bf5:
        b_min_ltd = st.slider(
            "Min Loans-to-Deposits (%)",
            min_value=0,
            max_value=130,
            value=85,
            step=5,
            key="t4_ltd",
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
            key="t4_sort",
        )

    # Backwards-compatible SQL expressions for new Schedule RC-E / RI columns
    brok_1yr_sql = safe_col_sql(
        avail_cols, "brokered_mat_le_1yr", "ROUND(m.brokered_mat_le_1yr / 1000.0, 1)", "NULL"
    )
    recip_sql = safe_col_sql(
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
        b_min_ltd,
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
               ROUND(m.loans_to_deposits * 100, 1) AS "Loans / Dep (%)",
               {gap_sql} AS "Funding Gap ($M)",
               ROUND(m.brokered_deposits / 1000.0, 1) AS "Brokered ($M)",
               ROUND(m.brokered_ratio * 100, 1) AS "Brokered / Dep (%)",
               {brok_1yr_sql} AS "Brok. Mat ≤1Y ($M)",
               {recip_sql} AS "Reciprocal / Dep (%)",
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
    bk1.metric("Qualified Target Banks", f"{len(broker_df):,}")
    if not broker_df.empty:
        pos_gap = broker_df["Funding Gap ($M)"].clip(lower=0).sum() / 1000.0
        tot_brok = broker_df["Brokered ($M)"].sum() / 1000.0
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

    styled_broker = broker_df.style.apply(
        style_broker_targets, axis=None
    ).format(
        {
            "Assets ($M)": "{:,.1f}",
            "Loans / Dep (%)": "{:.1f}",
            "Funding Gap ($M)": "{:,.1f}",
            "Brokered ($M)": "{:,.1f}",
            "Brokered / Dep (%)": "{:.1f}",
            "Brok. Mat ≤1Y ($M)": "{:,.1f}",
            "Reciprocal / Dep (%)": "{:.1f}",
            "Cost of Dep (%)": "{:.2f}",
            "Dep Growth YoY (%)": "{:.1f}",
            "FHLB / Assets (%)": "{:.1f}",
            "Liquid / Assets (%)": "{:.1f}",
            "Tier 1 Lev (%)": "{:.2f}",
            "Texas Ratio (%)": "{:.1f}",
            "CRE / Cap (%)": "{:.0f}",
            "Unrl G/L / CET1 (%)": "{:.1f}",
        },
        na_rep="—",
    )

    st.dataframe(styled_broker, use_container_width=True, hide_index=True)

    if not broker_df.empty:
        csv_bytes = broker_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Filtered Brokered Deposit Targets (CSV)",
            data=csv_bytes,
            file_name=f"brokered_deposit_targets_{b_selected_q}.csv",
            mime="text/csv",
        )

    with st.expander(
        "Brokered Deposit Qualification Guide, Regulatory Rules & MDRM Sources"
    ):
        st.markdown("""
#### How to Use This Screener as a Deposit Broker
* **Step 1 — Regulatory Eligibility (FDIC Section 29 / 12 CFR 337.6):** Keep the PCA gate set to **Well-Capitalized Only (Tier 1 Leverage ≥ 5.0%)** so every bank on the list can legally accept brokered deposits without an FDIC waiver or interest-rate cap.
* **Step 2 — Spot Funding Need & Headroom:** Look for **green/blue commercial signals**—banks with **Loans-to-Deposits ≥ 90%–100%**, **Brokered / Deposits between 1% and 15%** (already operationally onboarded with room to grow), and **FHLB / Assets ≥ 10%** (motivated to diversify collateralized borrowing).
* **Step 3 — Time the Outreach via the Rollover Wall:** Sort by **`Brokered Maturing ≤1Y ($M)`** (`RCONHK06 + RCONK220`) to target treasurers facing an imminent 12-month refinancing cliff.
* **Step 4 — Check Credit Guardrails:** Use **Texas Ratio**, **CRE / Cap**, and **Unrl G/L / CET1** to avoid pitching banks that risk falling below Well-Capitalized status before settlement.

---

#### FFIEC Call Report MDRM Sources Added for This Tab
* **Total Brokered Deposits:** Schedule RC-E, Mem. 1.b (`RCON2365`)
* **Brokered Maturing ≤ 1 Year:** Schedule RC-E, Mem. 1.d.(1) (`RCONHK06`, ≤ $250k) + Mem. 1.d.(3) (`RCONK220`, > $250k)
* **Total Reciprocal Deposits:** Schedule RC-E, Mem. 1.g (`RCONJH83`); **Brokered Reciprocal Deposits:** Schedule RC-O, Item 9 (`RCONG803`)
* **Annualized Cost of Deposits:** Schedule RI, Item 2.a (`RIAD4508 + RIAD0093 + RIADHK03 + RIADHK04 + RIAD4172`, annualized) / Total Deposits (`RCFD2200`/`RCON2200`)
""")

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
