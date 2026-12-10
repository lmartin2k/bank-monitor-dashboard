"""Zone 1: Regulatory & Private-Analyst Troubled-Bank Screener."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.config.glossaries import (
    SCREENER_GROUP1_MD,
    SCREENER_GROUP2_MD,
    SCREENER_GROUP3_MD,
)
from src.config.thresholds import (
    ADJ_TCE_CRITICAL,
    ADJ_TCE_SEVERE,
    ADJ_TCE_WATCH,
    CAMELS_MIN_COMPLETE,
    CAMELS_MIN_SPARSE,
    CAMELS_Z_SEVERE,
    CAMELS_Z_WATCH,
    CRE_CAP_GUIDANCE,
    LIQ_TO_UNINSURED_SEVERE,
    LIQ_TO_UNINSURED_WATCH,
    LTD_LOANED_UP,
    LTD_STRETCH,
    NIM_4Q_CHG_SEVERE_BPS,
    NIM_4Q_CHG_WATCH_BPS,
    NPA_TO_ASSETS_SEVERE,
    NPA_TO_ASSETS_WATCH,
    PCA_T1_LEV_CRITICAL,
    PCA_T1_LEV_UNDERCAP,
    PCA_T1_LEV_WELL_CAP,
    SCOR_PROXY_SEVERE,
    SCOR_PROXY_WATCH,
    TEXAS_RATIO_SEVERE,
    TEXAS_RATIO_WATCH,
    TIER_ORDER,
    UNINSURED_DEP_SEVERE,
    UNINSURED_DEP_WATCH,
    UNRL_GL_CET1_SEVERE,
    UNRL_GL_CET1_WATCH,
)
from src.data.db import (
    get_available_quarters,
    get_metrics_columns,
    run_query,
    safe_col_sql,
)
from src.ui.theme import ICON_BANK, ICON_GEAR, ICON_LAYERS, ICON_PULSE

st.markdown(
    f'<div class="sla-section-title">{ICON_BANK}Regulatory &amp; Private-Analyst Troubled-Bank Screener</div>',
    unsafe_allow_html=True,
)

quarters = get_available_quarters()
avail_cols = get_metrics_columns()

col_f1, col_f2, col_f3, col_f4, col_f5, col_f6 = st.columns(6)
with col_f1:
    selected_q = st.selectbox("Reporting Quarter", quarters, index=0, key="t1_q")
with col_f2:
    selected_tier = st.selectbox(
        "Asset Tier", ["All Tiers"] + TIER_ORDER, index=0, key="t1_tier"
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
    avail_cols, "nim_change_4q_bps", "ROUND(m.nim_change_4q_bps, 0)", "NULL"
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

tier_clause = ""
t1_params: list[object] = [selected_q, min_assets_m, min_camels_z, min_hist_npl_z]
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
    ORDER BY {order_map[sort_choice]}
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
    m3.metric("Median Texas Ratio", f"{watchlist_df['Texas Ratio (%)'].median():.1f}%")
    m4.metric(
        "Median Tier 1 Leverage", f"{watchlist_df['Tier 1 Lev (%)'].median():.2f}%"
    )
    m5.metric("Median Adj. TCE", f"{watchlist_df['Adj. TCE (%)'].median():.2f}%")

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


def style_threshold_cells(df: pd.DataFrame) -> pd.DataFrame:
    """Apply tiered regulatory and private-analyst threshold highlighting."""
    normal = (
        "background-color: #F4F7FA; color: #1A1A1A; font-family: 'Inter', sans-serif; font-weight: 600;"
    )
    severe = (
        "background-color: #FEE2E2; color: #B91C1C; font-family: 'Inter', sans-serif; font-weight: 700;"
    )
    moderate = (
        "background-color: #FEF3C7; color: #C2410C; font-family: 'Inter', sans-serif; font-weight: 700;"
    )
    critical = (
        "background-color: #991B1B; color: #FFFFFF; font-family: 'Inter', sans-serif; font-weight: 700;"
    )

    styles = pd.DataFrame(normal, index=df.index, columns=df.columns)

    c = ("5 Core Regulatory Indicators", "Texas Ratio (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v > TEXAS_RATIO_WATCH, c] = moderate
    styles.loc[v > TEXAS_RATIO_SEVERE, c] = severe

    c = ("5 Core Regulatory Indicators", "Tier 1 Lev (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v < PCA_T1_LEV_WELL_CAP, c] = moderate
    styles.loc[v < PCA_T1_LEV_UNDERCAP, c] = severe
    styles.loc[v <= PCA_T1_LEV_CRITICAL, c] = critical

    c = ("5 Core Regulatory Indicators", "Noncurr / Assets (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v > NPA_TO_ASSETS_WATCH, c] = moderate
    styles.loc[v > NPA_TO_ASSETS_SEVERE, c] = severe

    c = ("5 Core Regulatory Indicators", "CRE / Cap (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v > CRE_CAP_GUIDANCE, c] = severe

    c = ("5 Core Regulatory Indicators", "Unrl G/L / CET1 (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v < UNRL_GL_CET1_WATCH, c] = moderate
    styles.loc[v < UNRL_GL_CET1_SEVERE, c] = severe

    c = ("Private-Analyst Stress Proxies", "Adj. TCE (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v < ADJ_TCE_WATCH, c] = moderate
    styles.loc[v < ADJ_TCE_SEVERE, c] = severe
    styles.loc[v <= ADJ_TCE_CRITICAL, c] = critical

    c = ("Private-Analyst Stress Proxies", "Liq / Unins (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v < LIQ_TO_UNINSURED_WATCH, c] = moderate
    styles.loc[v < LIQ_TO_UNINSURED_SEVERE, c] = severe

    c = ("Private-Analyst Stress Proxies", "Loans / Dep (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v > LTD_STRETCH, c] = moderate
    styles.loc[v > LTD_LOANED_UP, c] = severe

    c = ("Private-Analyst Stress Proxies", "Uninsured (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v > UNINSURED_DEP_WATCH, c] = moderate
    styles.loc[v > UNINSURED_DEP_SEVERE, c] = severe

    c = ("Private-Analyst Stress Proxies", "NIM 4Q Chg (bps)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v < NIM_4Q_CHG_WATCH_BPS, c] = moderate
    styles.loc[v < NIM_4Q_CHG_SEVERE_BPS, c] = severe

    c = ("Distress Scores", "SCOR Proxy")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v >= SCOR_PROXY_WATCH, c] = moderate
    styles.loc[v >= SCOR_PROXY_SEVERE, c] = severe

    c = ("Distress Scores", "CAMELS Z")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v > CAMELS_Z_WATCH, c] = moderate
    styles.loc[v > CAMELS_Z_SEVERE, c] = severe

    c = ("Distress Scores", "CAMELS N")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v < CAMELS_MIN_COMPLETE, c] = moderate
    styles.loc[v < CAMELS_MIN_SPARSE, c] = severe

    return styles


styled_watchlist = display_wl.style.apply(style_threshold_cells, axis=None).format(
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

with st.expander(
    "📖 Troubled-Bank Screener Glossary: Regulatory Indicators, Private-Analyst Stress Proxies & Distress Scores",
    expanded=False,
):
    st.markdown(
        f"### {ICON_GEAR}Group 1: The 5 Core Regulatory Troubled-Bank Indicators",
        unsafe_allow_html=True,
    )
    st.markdown(SCREENER_GROUP1_MD)
    st.divider()
    st.markdown(
        f"### {ICON_PULSE}Group 2: Private-Analyst Stress Proxies *(BauerFinancial / Weiss / Veribanc Style)*",
        unsafe_allow_html=True,
    )
    st.markdown(SCREENER_GROUP2_MD)
    st.divider()
    st.markdown(
        f"### {ICON_LAYERS}Group 3: Composite Distress Scores *(Asset-Tier Peer-Grouped)*",
        unsafe_allow_html=True,
    )
    st.markdown(SCREENER_GROUP3_MD)
