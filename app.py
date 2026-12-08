import os
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Short Line Advisors | Bank & Digital Rail Monitor",
    page_icon="⚙️",
    layout="wide",
)

DB_PATH = "call_reports.db"

# ==========================================
# BRAND COLORS & INLINE MONO SVG ICONS
# (High-Contrast Short Line Advisors Palette)
# ==========================================
CHARCOAL = "#1A1A1A"
SLATE_BLUE = "#1E3A5F"
MED_DARK_BLUE = "#1E4D7B"   # Replaces light grey fonts for high readability
BLUE_GREY = "#4A6572"       # Replaces near-white fonts for secondary labels
STEEL_BLUE = "#3B6998"
BORDER_GREY = "#B0BEC5"
WHITE = "#FFFFFF"
MIDNIGHT_NAVY = "#0F2537"
ICE_BLUE_BG = "#EBF1F6"
ICE_BLUE_HOVER = "#DCE6F0"

PASTEL_PRIMARY_PALETTE = [
    "#5B9BD5",
    "#FF6961",
    "#F4C430",
    "#77DD77",
    "#B39EB5",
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

# ==========================================
# CUSTOM CSS: HIGH-CONTRAST WHITE, SLATE BLUE & BLUE-GREY THEME
# ==========================================
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&family=Playfair+Display:wght@500;600&display=swap');

    /* Crisp white background & dark charcoal body text */
    html, body, [class*="css"], .stApp {{
        background-color: {WHITE} !important;
        color: {CHARCOAL} !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 400;
    }}

    /* Header: Inter Bold */
    h1 {{
        font-family: 'Inter', sans-serif !important;
        font-weight: 700 !important;
        color: {CHARCOAL} !important;
        letter-spacing: -0.02em;
        margin-bottom: 0.1rem !important;
    }}

    /* Subheaders: Playfair Display Medium */
    h2, h3, .sla-subheader {{
        font-family: 'Playfair Display', serif !important;
        font-weight: 600 !important;
        color: {SLATE_BLUE} !important;
        letter-spacing: 0.01em;
    }}

    /* Top Brand Banner */
    .sla-header-box {{
        border-bottom: 2px solid {CHARCOAL};
        padding-bottom: 12px;
        margin-bottom: 18px;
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

    /* Section Header Bar with Mono Icon */
    .sla-section-title {{
        font-family: 'Playfair Display', serif;
        font-weight: 600;
        font-size: 1.35rem;
        color: {CHARCOAL};
        border-left: 4px solid {SLATE_BLUE};
        padding-left: 12px;
        margin: 8px 0 16px 0;
    }}

    /* High-contrast Widget Labels (Dropdowns, Sliders, Number Inputs) */
    label, .stSelectbox label, .stNumberInput label, .stSlider label,
    div[data-testid="stWidgetLabel"] p {{
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        color: {MED_DARK_BLUE} !important;
        font-size: 0.88rem !important;
    }}

    /* Closed Selectbox & Number Input (Force Crisp White on ALL Inner Layers) */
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

    /* Min Total Assets ($ Millions) Number Input — All Inner Wrappers & Step Buttons */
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

    /* Open Dropdown Menu Portal (Force White Surface & Dark Charcoal Text) */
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

    /* Slider Min/Max Tick & Value Text */
    div[data-testid="stTickBarMin"],
    div[data-testid="stTickBarMax"],
    div[data-testid="stThumbValue"] {{
        color: {BLUE_GREY} !important;
        font-weight: 600 !important;
    }}

    /* Metric KPI Cards */
    div[data-testid="stMetric"] {{
        background-color: #F4F7FA !important;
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
        font-size: 0.80rem !important;
        letter-spacing: 0.04em;
    }}
    div[data-testid="stMetricValue"] {{
        font-family: 'Inter', sans-serif !important;
        font-weight: 700 !important;
        color: {CHARCOAL} !important;
    }}

    /* Tabs Styling (Medium-Dark Blue Inactive, Slate Blue Active) */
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

    /* Expander (Glossary Window) Light Ice-Blue Header */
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

    /* Captions & Helper Text */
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

# ==========================================
# HEADER BANNER (MATCHED TO SHORT LINE ADVISORS)
# ==========================================
col_logo, col_title = st.columns([1, 7])
with col_logo:
    if os.path.exists("logo.png"):
        st.image("logo.png", width=95)
    else:
        st.markdown(
            f"""
            <div style="width:76px;height:76px;border-radius:50%;border:3px solid {CHARCOAL};display:flex;align-items:center;justify-content:center;background:#F4F7FA;margin-top:4px;">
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
        f"""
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

tab1, tab2, tab3 = st.tabs([
    "TROUBLED BANK SCREENER",
    "SINGLE-BANK 12Q TRAJECTORY",
    "STABLECOINS & DEPOSIT TOKENS",
])

# ==========================================
# TAB 1: TROUBLED BANK SCREENER
# ==========================================
with tab1:
    st.markdown(
        f'<div class="sla-section-title">{ICON_BANK}Cross-Sectional &amp; Rolling Anomaly Bank Distress Screener</div>',
        unsafe_allow_html=True,
    )

    col_f1, col_f2, col_f3, col_f4 = st.columns(4)
    with col_f1:
        selected_q = st.selectbox("Reporting Quarter", quarters, index=0)
    with col_f2:
        min_assets_m = st.number_input(
            "Min Total Assets ($ Millions)", min_value=0, value=100, step=50
        )
    with col_f3:
        min_camels_z = st.slider(
            "Min Composite CAMELS Z-Score",
            min_value=-1.0,
            max_value=4.0,
            value=1.0,
            step=0.25,
        )
    with col_f4:
        min_hist_npl_z = st.slider(
            "Min 12Q Rolling NPL Z-Score",
            min_value=-1.0,
            max_value=5.0,
            value=0.0,
            step=0.25,
        )

    sql = """
        SELECT b.cert_number AS "FDIC Cert",
               b.bank_name AS "Bank Name",
               b.state AS "State",
               ROUND(m.total_assets / 1000.0, 1) AS "Assets ($M)",
               ROUND(m.cet1_ratio * 100, 2) AS "CET1 (%)",
               ROUND(m.texas_ratio * 100, 1) AS "Texas Ratio (%)",
               ROUND(m.npa_to_assets * 100, 2) AS "NPA / Assets (%)",
               ROUND(m.uninsured_ratio * 100, 1) AS "Uninsured Dep (%)",
               ROUND(m.cre_to_tier1_plus_acl * 100, 0) AS "CRE / Cap (%)",
               ROUND(m.bank_z_score, 1) AS "Bank Z-Score",
               ROUND(m.altman_z_prime, 2) AS "Altman Z''",
               ROUND(m.z_hist_npl, 2) AS "12Q NPL Z",
               ROUND(m.composite_camels_z, 2) AS "CAMELS Z"
        FROM quarterly_metrics m
        JOIN banks b ON m.rssd_id = b.rssd_id
        WHERE m.report_date = ?
          AND (m.total_assets / 1000.0) >= ?
          AND COALESCE(m.composite_camels_z, -99) >= ?
          AND COALESCE(m.z_hist_npl, -99) >= ?
        ORDER BY m.composite_camels_z DESC
        LIMIT 250
    """
    watchlist_df = run_query(
        sql, (selected_q, min_assets_m, min_camels_z, min_hist_npl_z)
    )

    m1, m2, m3 = st.columns(3)
    m1.metric("Flagged Institutions", f"{len(watchlist_df):,}")
    if not watchlist_df.empty:
        m2.metric(
            "Combined Flagged Assets",
            f"${watchlist_df['Assets ($M)'].sum() / 1000:,.1f} B",
        )
        m3.metric(
            "Median Texas Ratio", f"{watchlist_df['Texas Ratio (%)'].median():.1f}%"
        )

    def style_threshold_cells(df):
        # Match non-breached cells to the KPI summary cards (#F4F7FA bg + #1A1A1A dark charcoal text)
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

        styles = pd.DataFrame(NORMAL, index=df.index, columns=df.columns)

      # 1. CAMELS Z: > +1.50 Moderate, > +2.00 Severe
      if "CAMELS Z" in df.columns:
        v = pd.to_numeric(df["CAMELS Z"], errors="coerce")
        styles.loc[v > 1.50, "CAMELS Z"] = MODERATE
        styles.loc[v > 2.00, "CAMELS Z"] = SEVERE

      # 2. 12Q NPL Z: > +2.00 SD Severe (single threshold in Section 1)
      if "12Q NPL Z" in df.columns:
        v = pd.to_numeric(df["12Q NPL Z"], errors="coerce")
        styles.loc[v > 2.00, "12Q NPL Z"] = SEVERE

      # 3. CET1 (%): < 7.0% Moderate (Conservation Buffer), < 4.5% Severe (Undercapitalized)
      if "CET1 (%)" in df.columns:
        v = pd.to_numeric(df["CET1 (%)"], errors="coerce")
        styles.loc[v < 7.0, "CET1 (%)"] = MODERATE
        styles.loc[v < 4.5, "CET1 (%)"] = SEVERE

      # 4. Texas Ratio (%): > 50% Moderate, > 100% Severe
      if "Texas Ratio (%)" in df.columns:
        v = pd.to_numeric(df["Texas Ratio (%)"], errors="coerce")
        styles.loc[v > 50.0, "Texas Ratio (%)"] = MODERATE
        styles.loc[v > 100.0, "Texas Ratio (%)"] = SEVERE

      # 5. NPA / Assets (%): > 2.0% Moderate, > 5.0% Severe
      if "NPA / Assets (%)" in df.columns:
        v = pd.to_numeric(df["NPA / Assets (%)"], errors="coerce")
        styles.loc[v > 2.0, "NPA / Assets (%)"] = MODERATE
        styles.loc[v > 5.0, "NPA / Assets (%)"] = SEVERE

      # 6. Uninsured Dep (%): > 40% Moderate, > 50% Severe
      if "Uninsured Dep (%)" in df.columns:
        v = pd.to_numeric(df["Uninsured Dep (%)"], errors="coerce")
        styles.loc[v > 40.0, "Uninsured Dep (%)"] = MODERATE
        styles.loc[v > 50.0, "Uninsured Dep (%)"] = SEVERE

      # 7. CRE / Cap (%): > 300% Severe (single supervisory trigger in Section 1)
      if "CRE / Cap (%)" in df.columns:
        v = pd.to_numeric(df["CRE / Cap (%)"], errors="coerce")
        styles.loc[v > 300.0, "CRE / Cap (%)"] = SEVERE

      # 8. Bank Z-Score: < 10.0 Severe (single threshold in Section 1)
      if "Bank Z-Score" in df.columns:
        v = pd.to_numeric(df["Bank Z-Score"], errors="coerce")
        styles.loc[v < 10.0, "Bank Z-Score"] = SEVERE

      # 9. Altman Z'': 1.10 - 2.60 Moderate (Grey Zone), < 1.10 Severe (Distress Zone)
      if "Altman Z''" in df.columns:
        v = pd.to_numeric(df["Altman Z''"], errors="coerce")
        styles.loc[(v >= 1.10) & (v <= 2.60), "Altman Z''"] = MODERATE
        styles.loc[v < 1.10, "Altman Z''"] = SEVERE

      return styles

    styled_watchlist = watchlist_df.style.apply(
        style_threshold_cells, axis=None
    ).format(
        {
            "Assets ($M)": "{:,.1f}",
            "CET1 (%)": "{:.2f}",
            "Texas Ratio (%)": "{:.1f}",
            "NPA / Assets (%)": "{:.2f}",
            "Uninsured Dep (%)": "{:.1f}",
            "CRE / Cap (%)": "{:.0f}",
            "Bank Z-Score": "{:.1f}",
            "Altman Z''": "{:.2f}",
            "12Q NPL Z": "{:.2f}",
            "CAMELS Z": "{:.2f}",
        },
        na_rep="—",
    )

    st.dataframe(styled_watchlist, use_container_width=True, hide_index=True)

    with st.expander(
        "Metric Glossary, Troubled-Bank Red Flags & Screening Methodology"
    ):
        st.markdown(
            f"### {ICON_GEAR}Why Composite CAMELS Z-Score & 12Q Rolling NPL Z-Score Are Used as Primary Screens",
            unsafe_allow_html=True,
        )
        st.markdown("""
* **Why Composite CAMELS Z-Score instead of a single ratio?** Bank failures rarely stem from one isolated metric—they occur when **multiple vulnerabilities compound simultaneously** (thin capital, rising bad loans, weak earnings, and runnable uninsured deposits). A single credit ratio misses liquidity-driven runs (such as SVB), while a capital-only screen misses rapidly deteriorating loan books. Combining peer-normalized Z-scores across Capital, Asset Quality, Earnings, and Liquidity surfaces multi-factor distress early.
* **Why 12Q Rolling NPL Z-Score alongside Peer Z-Scores?** Peer Z-scores identify which banks look weakest *relative to peers today*, whereas the **12-Quarter Rolling NPL Z-Score** measures whether a bank's nonperforming loans just spiked abnormally *compared to its own 3-year baseline*. Catching a bank jumping from `0.2%` to `1.4%` NPAs flags acute underwriting deterioration quarters before it reaches absolute regulatory failure thresholds.

---

#### Metric Definitions & Troubled-Bank Warning Thresholds

* **CAMELS Z (`composite_camels_z`):** Equal-weighted composite of peer-group Z-scores across CET1 Capital (-), NPA Ratio (+), Texas Ratio (+), ROA (-), Liquid Assets (-), and Uninsured Deposits (+). *Troubled Signal:* **> +1.50** indicates severe multi-factor peer outlier status; **> +2.00** warrants immediate scrutiny.
* **12Q NPL Z (`z_hist_npl`):** Standard deviations that current Nonperforming Loans sit above the bank's own trailing 12-quarter average. *Troubled Signal:* **> +2.00 SD** signals a statistically abnormal break in credit quality vs. the bank's recent history.
* **CET1 (%):** Common Equity Tier 1 Capital divided by Risk-Weighted Assets (blank for CBLR community banks). *Troubled Signal:* **< 7.0%** approaches regulatory capital conservation buffer minimums; **< 4.5%** is undercapitalized.
* **Texas Ratio (%):** `(Nonaccrual Loans + 90+ DPD + OREO) / (Tangible Equity + Allowance for Credit Losses)`. *Troubled Signal:* **> 50%** signals elevated solvency pressure; **> 100%** historically correlates with high failure risk.
* **NPA / Assets (%):** Nonperforming Assets (nonaccrual, 90+ days past due, and foreclosed real estate) as a % of Total Assets. *Troubled Signal:* **> 2.0%** indicates meaningful asset quality stress; **> 5.0%** indicates severe distress.
* **Uninsured Dep (%):** Estimated deposits above the $250,000 FDIC insurance cap as a % of Total Deposits. *Troubled Signal:* **> 40%–50%** creates heightened run vulnerability if confidence wavers or unrealized losses exist.
* **CRE / Cap (%):** Total Commercial Real Estate loans divided by `(Tier 1 Capital + ACL)`. *Troubled Signal:* **> 300%** (combined with >50% 3-year CRE growth) triggers federal interagency CRE concentration guidance.
* **Bank Z-Score:** `(ROA + Equity/Assets) / StdDev(ROA)` — number of standard deviations ROA must fall to wipe out equity. *Troubled Signal:* **Lower is riskier.** Values **< 10** (or falling sharply) indicate thin earnings/capital cushion against shocks.
* **Altman Z'':** Modified 4-factor Altman distress score adapted for financial/non-manufacturing firms. *Troubled Signal:* **< 1.10** = Distress Zone; **1.10–2.60** = Grey Zone; **> 2.60** = Safe Zone.
""")

# ==========================================
# TAB 2: SINGLE-BANK 12Q HISTORICAL TRAJECTORY
# ==========================================
with tab2:
  st.markdown(
      f'<div class="sla-section-title">{ICON_GEAR}Single-Bank 12-Quarter'
      " Trajectory &amp; Thematic Risk Portfolios</div>",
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

  hist = run_query(
      """
        SELECT report_date,
               total_assets / 1000.0 AS assets_m,
               total_liabilities / 1000.0 AS liabilities_m,
               total_equity / 1000.0 AS equity_m,
               total_deposits / 1000.0 AS deposits_m,
               roa * 100 AS roa_pct,
               composite_camels_z,
               z_hist_npl,
               z_hist_uninsured_qoq,
               cet1_ratio * 100 AS cet1_pct,
               tier1_leverage_ratio * 100 AS leverage_pct,
               texas_ratio * 100 AS texas_pct,
               npa_to_assets * 100 AS npa_pct,
               uninsured_ratio * 100 AS uninsured_pct,
               uninsured_deposits / 1000.0 AS uninsured_m,
               liquid_assets / 1000.0 AS liquid_m,
               brokered_ratio * 100 AS brokered_pct,
               cre_to_tier1_plus_acl * 100 AS cre_pct,
               ndfi_loans / 1000.0 AS ndfi_m,
               (ndfi_loans / NULLIF(tier1_capital + acl_loans, 0)) * 100 AS ndfi_cap_pct,
               afs_unrealized_gl / 1000.0 AS afs_gl_m,
               htm_unrealized_gl / 1000.0 AS htm_gl_m,
               ((afs_unrealized_gl + htm_unrealized_gl) / NULLIF(tier1_capital, 0)) * 100 AS sec_gl_cap_pct,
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
        st.info(info_msg or f"**{title}:** Not reported by this institution.")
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

    sub1, sub2, sub3, sub4, sub5, sub6 = st.tabs([
        "1. Overview & Balance Sheet",
        "2. Capital & Solvency Z-Scores",
        "3. Liquidity & Uninsured Deposits",
        "4. Credit Quality & CRE",
        "5. NDFI & Wholesale Lending",
        "6. Securities (AFS/HTM) & 1-4 Family / RMBS",
    ])

    # SUB-TAB 1: OVERVIEW, ADDRESS, PARENT BHC & BALANCE SHEET
    with sub1:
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
            tkr = (
                f" | Ticker: **{b['ticker']}**" if pd.notna(b["ticker"]) else ""
            )
            lei = f" | LEI: `{b['lei']}`" if pd.notna(b["lei"]) else ""
            cik = (
                f" | SEC CIK: `{b['sec_cik']}`"
                if pd.notna(b["sec_cik"])
                else ""
            )
            prm = (
                f" | PERMCO: `{int(b['permco'])}`"
                if pd.notna(b["permco"])
                else ""
            )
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

      k1, k2, k3, k4, k5 = st.columns(5)
      k1.metric(
          f"Total Assets ({latest['report_date']})",
          f"${latest['assets_m']:,.1f} M",
      )
      k2.metric("Total Liabilities", f"${latest['liabilities_m']:,.1f} M")
      k3.metric("Total Equity", f"${latest['equity_m']:,.1f} M")
      k4.metric("Total Deposits", f"${latest['deposits_m']:,.1f} M")
      k5.metric("Annualized ROA", f"{latest['roa_pct']:.2f}%")

      if bhc_latest_row is not None:
        st.caption(
            "Consolidated Parent Holding Company (FR Y-9C —"
            f" {bhc_latest_row['report_date']}): Assets"
            f" ${bhc_latest_row['total_assets']/1e6:,.2f}B | CET1"
            f" {bhc_latest_row['cet1_ratio']*100:.2f}% | Texas Ratio"
            f" {bhc_latest_row['texas_ratio']*100:.1f}% | Bank Z-Score"
            f" {bhc_latest_row['bank_z_score']:.1f}"
        )

      c1, c2 = st.columns(2)
      with c1:
        fig_ratios = px.line(
            hist,
            x="report_date",
            y=[
                "cet1_pct",
                "leverage_pct",
                "texas_pct",
                "npa_pct",
                "uninsured_pct",
            ],
            markers=True,
            color_discrete_sequence=PASTEL_PRIMARY_PALETTE,
            title="Core Capital, Credit & Funding Ratios (%)",
            labels={
                "value": "Percentage (%)",
                "report_date": "Quarter",
                "variable": "Metric",
            },
        )
        fig_ratios.update_traces(line=dict(width=3), marker=dict(size=7))
        st.plotly_chart(style_sla_chart(fig_ratios), use_container_width=True)

      with c2:
        fig_bs = px.line(
            hist,
            x="report_date",
            y=["assets_m", "liabilities_m", "deposits_m", "equity_m"],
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

    # SUB-TAB 2: CAPITAL & SOLVENCY Z-SCORES
    with sub2:
      r1c1, r1c2 = st.columns(2)
      with r1c1:
        plot_box(
            "composite_camels_z",
            "1. Composite CAMELS Z-Score",
            "Composite Z",
            PASTEL_PRIMARY_PALETTE[0],
            [
                (1.50, "+1.50 Severe Outlier", "dash", SLATE_BLUE),
                (2.00, "+2.00 Acute Distress", "dot", CHARCOAL),
            ],
        )
      with r1c2:
        plot_box(
            "cet1_pct",
            "3. Common Equity Tier 1 (CET1) Ratio (%)",
            "CET1 (%)",
            PASTEL_PRIMARY_PALETTE[0],
            [
                (7.0, "7.0% Conservation Buffer", "dash", SLATE_BLUE),
                (4.5, "4.5% Undercapitalized", "dot", CHARCOAL),
            ],
        )
      r2c1, r2c2 = st.columns(2)
      with r2c1:
        plot_box(
            "bank_z_score",
            "8. Bank Z-Score (Distance to Default)",
            "Bank Z-Score",
            PASTEL_PRIMARY_PALETTE[3],
            [(10.0, "< 10.0 Thin Cushion", "dash", CHARCOAL)],
        )
      with r2c2:
        plot_box(
            "altman_z_prime",
            "9. Modified Altman Z''-Score",
            "Altman Z''",
            PASTEL_PRIMARY_PALETTE[2],
            [
                (2.60, "2.60 Safe Zone", "dash", SLATE_BLUE),
                (1.10, "1.10 Distress Zone", "dot", CHARCOAL),
            ],
        )

    # SUB-TAB 3: LIQUIDITY & UNINSURED DEPOSITS
    with sub3:
      l1c1, l1c2 = st.columns(2)
      with l1c1:
        plot_box(
            "uninsured_pct",
            "6. Uninsured Deposit Ratio (%)",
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
        fig_liq = px.line(
            hist,
            x="report_date",
            y=["uninsured_m", "liquid_m"],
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
            "brokered_pct",
            "Brokered Deposits / Total Deposits (%)",
            "Brokered (%)",
            PASTEL_PRIMARY_PALETTE[2],
            [(15.0, "15% Wholesale Reliance Watch", "dash", SLATE_BLUE)],
        )

    # SUB-TAB 4: CREDIT QUALITY & CRE EXPOSURE
    with sub4:
      cr1c1, cr1c2 = st.columns(2)
      with cr1c1:
        plot_box(
            "z_hist_npl",
            "2. 12-Quarter Rolling NPL Z-Score",
            "Rolling Z (SD)",
            PASTEL_PRIMARY_PALETTE[1],
            [(2.00, "+2.00 SD Credit Break", "dash", CHARCOAL)],
        )
      with cr1c2:
        plot_box(
            "texas_pct",
            "4. Texas Ratio (%)",
            "Texas Ratio (%)",
            PASTEL_PRIMARY_PALETTE[1],
            [
                (50.0, "50% Elevated Strain", "dash", SLATE_BLUE),
                (100.0, "100% High Failure Risk", "dot", CHARCOAL),
            ],
        )
      cr2c1, cr2c2 = st.columns(2)
      with cr2c1:
        plot_box(
            "npa_pct",
            "5. Nonperforming Assets / Total Assets (%)",
            "NPA / Assets (%)",
            PASTEL_PRIMARY_PALETTE[2],
            [
                (2.0, "2.0% Stress", "dash", SLATE_BLUE),
                (5.0, "5.0% Severe Distress", "dot", CHARCOAL),
            ],
        )
      with cr2c2:
        plot_box(
            "cre_pct",
            "7. CRE Concentration / (Tier 1 + ACL) (%)",
            "CRE / Cap (%)",
            PASTEL_PRIMARY_PALETTE[3],
            [(300.0, "300% Supervisory Guidance", "dash", CHARCOAL)],
        )

    # SUB-TAB 5: NDFI & WHOLESALE LENDING
    with sub5:
      n1c1, n1c2 = st.columns(2)
      with n1c1:
        plot_box(
            "ndfi_m",
            "Loans to Nondepository Financial Institutions ($ Millions)",
            "NDFI Loans ($M)",
            PASTEL_PRIMARY_PALETTE[0],
        )
      with n1c2:
        plot_box(
            "ndfi_cap_pct",
            "NDFI Loans / (Tier 1 Capital + ACL) (%)",
            "NDFI / Cap (%)",
            PASTEL_PRIMARY_PALETTE[1],
            [(100.0, "100% Capital Concentration", "dash", CHARCOAL)],
        )

    # SUB-TAB 6: SECURITIES (AFS/HTM) & 1-4 FAMILY / RMBS
    with sub6:
      s1c1, s1c2 = st.columns(2)
      with s1c1:
        fig_gl = px.line(
            hist,
            x="report_date",
            y=["afs_gl_m", "htm_gl_m"],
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
            "sec_gl_cap_pct",
            "Combined AFS + HTM Unrealized G/L (% of Tier 1 Capital)",
            "% of Tier 1 Cap",
            PASTEL_PRIMARY_PALETTE[4],
            [(-25.0, "-25% AOCI Capital Drag", "dash", CHARCOAL)],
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

        # ------------------------------------------
        # SECTION A: REGULATED PAYMENT STABLECOINS
        # ------------------------------------------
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

        # ------------------------------------------
        # SECTION B: BANK-ISSUED DEPOSIT TOKENS
        # ------------------------------------------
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
