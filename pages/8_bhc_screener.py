"""Zone 2: Bank Holding Company Supervisory & Leverage Screener (LFI / RFI Proxies)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.config.glossaries import (
    BHC_SCREENER_GROUP1_MD,
    BHC_SCREENER_GROUP2_MD,
    BHC_SCREENER_GROUP3_MD,
)
from src.config.thresholds import (
    ADJ_TCE_CRITICAL,
    ADJ_TCE_SEVERE,
    ADJ_TCE_WATCH,
    BASEL_CET1_BUFFER,
    BASEL_CET1_UNDERCAP,
    BHC_TIER_GSIB,
    BHC_TIER_LARGE_REG,
    BHC_TIER_MIDSIZE,
    BHC_TIER_ORDER,
    BHC_TIER_SMALL,
    DOUBLE_LEVERAGE_SEVERE,
    DOUBLE_LEVERAGE_WATCH,
    NONBANK_SHARE_SEVERE,
    NONBANK_SHARE_WATCH,
    PARENT_CASH_RUNWAY_SEVERE,
    PARENT_CASH_RUNWAY_WATCH,
    PARENT_DTE_SEVERE,
    PARENT_DTE_WATCH,
    PCA_T1_LEV_CRITICAL,
    PCA_T1_LEV_UNDERCAP,
    PCA_T1_LEV_WELL_CAP,
    ROA_BREAKEVEN,
    ROA_WEAK,
    SCOR_PROXY_SEVERE,
    SCOR_PROXY_WATCH,
    SUB_DIV_RELIANCE_SEVERE,
    SUB_DIV_RELIANCE_WATCH,
    TEXAS_RATIO_SEVERE,
    TEXAS_RATIO_WATCH,
    UNRL_GL_CET1_SEVERE,
    UNRL_GL_CET1_WATCH,
)
from src.data.db import get_metrics_columns, run_query, safe_col_sql
from src.ui.theme import ICON_BANK, ICON_GEAR, ICON_LAYERS, ICON_PULSE

st.markdown(
    f'<div class="sla-section-title">{ICON_BANK}Bank Holding Company Supervisory &amp; '
    "Leverage Screener (LFI / RFI Proxies)</div>",
    unsafe_allow_html=True,
)

tables = set(run_query("SELECT name FROM sqlite_master WHERE type='table'")["name"].tolist())
if "bhc_quarterly_metrics" not in tables:
    st.warning(
        "No `bhc_quarterly_metrics` table found in `call_reports.db`. "
        "Rebuild `call_reports.db` with FR Y-9C / FR Y-9LP data."
    )
    st.stop()

bhc_cols = set(run_query("PRAGMA table_info(bhc_quarterly_metrics)")["name"].tolist())
bank_cols = get_metrics_columns()
has_hc = "holding_companies" in tables

bhc_quarters = run_query(
    "SELECT DISTINCT report_date FROM bhc_quarterly_metrics ORDER BY report_date DESC"
)["report_date"].tolist()

if not bhc_quarters:
    st.info("No BHC quarterly records available.")
    st.stop()

f1, f2, f3, f4, f5 = st.columns(5)
with f1:
    sel_q = st.selectbox("Reporting Quarter", bhc_quarters, index=0, key="bhc_s_q")
with f2:
    sel_tier = st.selectbox("Tailoring Tier", ["All Tiers"] + BHC_TIER_ORDER, index=0, key="bhc_s_tier")
with f3:
    min_assets_b = st.number_input("Min Assets ($B)", min_value=0.0, value=3.0, step=5.0, key="bhc_s_mina")
with f4:
    min_double_lev = st.slider("Min Double Leverage (%)", 0, 200, 0, 5, key="bhc_s_dl")
with f5:
    sort_by = st.selectbox(
        "Rank BHCs By",
        [
            "Double Leverage (%) (High)",
            "Adjusted TCE (%) (Low)",
            "Max Child SCOR (High)",
            "Texas Ratio (%) (High)",
            "Non-Bank Share (%) (High)",
            "Cash Runway (Yrs) (Low)",
            "Consolidated Assets ($B) (High)",
        ],
        index=0,
        key="bhc_s_sort",
    )

tier_case_sql = (
    f"CASE WHEN m.total_assets >= 250000000 THEN '{BHC_TIER_GSIB}' "
    f"WHEN m.total_assets >= 100000000 THEN '{BHC_TIER_LARGE_REG}' "
    f"WHEN m.total_assets >= 10000000 THEN '{BHC_TIER_MIDSIZE}' "
    f"ELSE '{BHC_TIER_SMALL}' END"
)

hc_join = "LEFT JOIN holding_companies h ON m.parent_rssd_id = h.parent_rssd_id" if has_hc else ""
hc_name_expr = "COALESCE(h.bhc_name, 'Parent BHC #' || m.parent_rssd_id)" if has_hc else "'Parent BHC #' || m.parent_rssd_id"
hc_tkr_expr = "h.ticker" if has_hc else "NULL"
hc_st_expr = "h.bhc_state" if has_hc else "NULL"

scor_sub_expr = safe_col_sql(bank_cols, "scor_proxy_score", "MAX(q.scor_proxy_score)", "NULL")
dl_expr = safe_col_sql(bhc_cols, "double_leverage_ratio", "ROUND(m.double_leverage_ratio * 100, 1)")
dte_expr = safe_col_sql(bhc_cols, "parent_debt_to_equity", "ROUND(m.parent_debt_to_equity * 100, 1)")
rw_expr = safe_col_sql(bhc_cols, "parent_cash_runway_yrs", "ROUND(m.parent_cash_runway_yrs, 2)")
div_expr = safe_col_sql(bhc_cols, "sub_dividend_reliance", "ROUND(m.sub_dividend_reliance * 100, 1)")
atce_expr = safe_col_sql(bhc_cols, "bhc_adj_tce_ratio", "ROUND(m.bhc_adj_tce_ratio * 100, 2)")

order_map = {
    "Double Leverage (%) (High)": '"Double Lev (%)" DESC',
    "Adjusted TCE (%) (Low)": '"Adj. TCE (%)" ASC',
    "Max Child SCOR (High)": '"Max Child SCOR" DESC',
    "Texas Ratio (%) (High)": '"Texas Ratio (%)" DESC',
    "Non-Bank Share (%) (High)": '"Non-Bank Share (%)" DESC',
    "Cash Runway (Yrs) (Low)": '"Cash Runway (Yrs)" ASC',
    "Consolidated Assets ($B) (High)": '"Assets ($B)" DESC',
}

where_parts = ["m.report_date = ?", "(m.total_assets / 1e6) >= ?"]
params: list[object] = [sel_q, min_assets_b]
if sel_tier != "All Tiers":
    where_parts.append(f"({tier_case_sql}) = ?")
    params.append(sel_tier)
if min_double_lev > 0 and "double_leverage_ratio" in bhc_cols:
    where_parts.append("COALESCE(m.double_leverage_ratio * 100.0, 0.0) >= ?")
    params.append(min_double_lev)

sql = f"""
    WITH sub_rollup AS (
        SELECT b.parent_rssd_id,
               q.report_date,
               COUNT(DISTINCT q.rssd_id) AS bank_subs,
               SUM(q.total_assets) AS sub_assets,
               {scor_sub_expr} AS max_child_scor
        FROM quarterly_metrics q
        JOIN banks b ON q.rssd_id = b.rssd_id
        WHERE b.parent_rssd_id IS NOT NULL AND b.parent_rssd_id > 0
        GROUP BY b.parent_rssd_id, q.report_date
    )
    SELECT {hc_name_expr} AS "BHC Name",
           {hc_tkr_expr} AS "Ticker",
           {hc_st_expr} AS "State",
           ROUND(m.total_assets / 1e6, 2) AS "Assets ($B)",
           ROUND(m.cet1_ratio * 100, 2) AS "CET1 (%)",
           ROUND(m.tier1_leverage_ratio * 100, 2) AS "Tier 1 Lev (%)",
           {atce_expr} AS "Adj. TCE (%)",
           ROUND(m.texas_ratio * 100, 1) AS "Texas Ratio (%)",
           ROUND(m.unrealized_gl_to_cet1 * 100, 1) AS "Unrl G/L / CET1 (%)",
           ROUND(m.roa * 100, 2) AS "ROA (%)",
           {dl_expr} AS "Double Lev (%)",
           {dte_expr} AS "Parent D/E (%)",
           {rw_expr} AS "Cash Runway (Yrs)",
           {div_expr} AS "Div Reliance (%)",
           CASE
               WHEN s.sub_assets IS NOT NULL AND m.total_assets > 0
               THEN ROUND(((m.total_assets - s.sub_assets) / m.total_assets) * 100.0, 1)
               ELSE NULL
           END AS "Non-Bank Share (%)",
           COALESCE(s.bank_subs, 0) AS "Bank Subs",
           ROUND(s.max_child_scor, 1) AS "Max Child SCOR"
    FROM bhc_quarterly_metrics m
    {hc_join}
    LEFT JOIN sub_rollup s
           ON m.parent_rssd_id = s.parent_rssd_id
          AND m.report_date = s.report_date
    WHERE {" AND ".join(where_parts)}
    ORDER BY {order_map[sort_by]}
    LIMIT 250
"""
bhc_df = run_query(sql, tuple(params))

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Matched Holding Companies", f"{len(bhc_df):,}")
if not bhc_df.empty:
    k2.metric("Combined Assets", f"${bhc_df['Assets ($B)'].sum() / 1000.0:,.2f} T")
    k3.metric("Median CET1", f"{bhc_df['CET1 (%)'].median():.2f}%")
    dl_med = bhc_df["Double Lev (%)"].median()
    k4.metric("Median Double Leverage", f"{dl_med:.1f}%" if pd.notna(dl_med) else "—")
    nb_med = bhc_df["Non-Bank Share (%)"].median()
    k5.metric("Median Non-Bank Share", f"{nb_med:.1f}%" if pd.notna(nb_med) else "—")

grouped_cols = pd.MultiIndex.from_tuples([
    ("Holding Company", "BHC Name"),
    ("Holding Company", "Ticker"),
    ("Holding Company", "State"),
    ("Holding Company", "Assets ($B)"),
    ("Consolidated Solvency (FR Y-9C)", "CET1 (%)"),
    ("Consolidated Solvency (FR Y-9C)", "Tier 1 Lev (%)"),
    ("Consolidated Solvency (FR Y-9C)", "Adj. TCE (%)"),
    ("Consolidated Solvency (FR Y-9C)", "Texas Ratio (%)"),
    ("Consolidated Solvency (FR Y-9C)", "Unrl G/L / CET1 (%)"),
    ("Consolidated Solvency (FR Y-9C)", "ROA (%)"),
    ("Parent-Only & Structural (FR Y-9LP)", "Double Lev (%)"),
    ("Parent-Only & Structural (FR Y-9LP)", "Parent D/E (%)"),
    ("Parent-Only & Structural (FR Y-9LP)", "Cash Runway (Yrs)"),
    ("Parent-Only & Structural (FR Y-9LP)", "Div Reliance (%)"),
    ("Parent-Only & Structural (FR Y-9LP)", "Non-Bank Share (%)"),
    ("Subsidiary Roll-Up", "Bank Subs"),
    ("Subsidiary Roll-Up", "Max Child SCOR"),
])
disp_bhc = bhc_df.copy()
disp_bhc.columns = grouped_cols


def style_bhc_cells(df: pd.DataFrame) -> pd.DataFrame:
    normal = "background-color: #F4F7FA; color: #1A1A1A; font-family: 'Inter', sans-serif; font-weight: 600;"
    moderate = "background-color: #FEF3C7; color: #C2410C; font-family: 'Inter', sans-serif; font-weight: 700;"
    severe = "background-color: #FEE2E2; color: #B91C1C; font-family: 'Inter', sans-serif; font-weight: 700;"
    critical = "background-color: #991B1B; color: #FFFFFF; font-family: 'Inter', sans-serif; font-weight: 700;"

    styles = pd.DataFrame(normal, index=df.index, columns=df.columns)

    c = ("Consolidated Solvency (FR Y-9C)", "CET1 (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v < BASEL_CET1_BUFFER, c] = moderate
    styles.loc[v < BASEL_CET1_UNDERCAP, c] = severe

    c = ("Consolidated Solvency (FR Y-9C)", "Tier 1 Lev (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v < PCA_T1_LEV_WELL_CAP, c] = moderate
    styles.loc[v < PCA_T1_LEV_UNDERCAP, c] = severe
    styles.loc[v <= PCA_T1_LEV_CRITICAL, c] = critical

    c = ("Consolidated Solvency (FR Y-9C)", "Adj. TCE (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v < ADJ_TCE_WATCH, c] = moderate
    styles.loc[v < ADJ_TCE_SEVERE, c] = severe
    styles.loc[v <= ADJ_TCE_CRITICAL, c] = critical

    c = ("Consolidated Solvency (FR Y-9C)", "Texas Ratio (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v > TEXAS_RATIO_WATCH, c] = moderate
    styles.loc[v > TEXAS_RATIO_SEVERE, c] = severe

    c = ("Consolidated Solvency (FR Y-9C)", "Unrl G/L / CET1 (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v < UNRL_GL_CET1_WATCH, c] = moderate
    styles.loc[v < UNRL_GL_CET1_SEVERE, c] = severe

    c = ("Consolidated Solvency (FR Y-9C)", "ROA (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v < ROA_WEAK, c] = moderate
    styles.loc[v < ROA_BREAKEVEN, c] = severe

    c = ("Parent-Only & Structural (FR Y-9LP)", "Double Lev (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v > DOUBLE_LEVERAGE_WATCH, c] = moderate
    styles.loc[v > DOUBLE_LEVERAGE_SEVERE, c] = severe

    c = ("Parent-Only & Structural (FR Y-9LP)", "Parent D/E (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v > PARENT_DTE_WATCH, c] = moderate
    styles.loc[v > PARENT_DTE_SEVERE, c] = severe

    c = ("Parent-Only & Structural (FR Y-9LP)", "Cash Runway (Yrs)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v < PARENT_CASH_RUNWAY_WATCH, c] = moderate
    styles.loc[v < PARENT_CASH_RUNWAY_SEVERE, c] = severe

    c = ("Parent-Only & Structural (FR Y-9LP)", "Div Reliance (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v > SUB_DIV_RELIANCE_WATCH, c] = moderate
    styles.loc[v > SUB_DIV_RELIANCE_SEVERE, c] = severe

    c = ("Parent-Only & Structural (FR Y-9LP)", "Non-Bank Share (%)")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v > NONBANK_SHARE_WATCH, c] = moderate
    styles.loc[v > NONBANK_SHARE_SEVERE, c] = severe

    c = ("Subsidiary Roll-Up", "Max Child SCOR")
    v = pd.to_numeric(df[c], errors="coerce")
    styles.loc[v >= SCOR_PROXY_WATCH, c] = moderate
    styles.loc[v >= SCOR_PROXY_SEVERE, c] = severe

    return styles


styled_bhc = disp_bhc.style.apply(style_bhc_cells, axis=None).format(
    {
        ("Holding Company", "Assets ($B)"): "{:,.2f}",
        ("Consolidated Solvency (FR Y-9C)", "CET1 (%)"): "{:.2f}",
        ("Consolidated Solvency (FR Y-9C)", "Tier 1 Lev (%)"): "{:.2f}",
        ("Consolidated Solvency (FR Y-9C)", "Adj. TCE (%)"): "{:.2f}",
        ("Consolidated Solvency (FR Y-9C)", "Texas Ratio (%)"): "{:.1f}",
        ("Consolidated Solvency (FR Y-9C)", "Unrl G/L / CET1 (%)"): "{:.1f}",
        ("Consolidated Solvency (FR Y-9C)", "ROA (%)"): "{:.2f}",
        ("Parent-Only & Structural (FR Y-9LP)", "Double Lev (%)"): "{:.1f}",
        ("Parent-Only & Structural (FR Y-9LP)", "Parent D/E (%)"): "{:.1f}",
        ("Parent-Only & Structural (FR Y-9LP)", "Cash Runway (Yrs)"): "{:.2f}",
        ("Parent-Only & Structural (FR Y-9LP)", "Div Reliance (%)"): "{:.1f}",
        ("Parent-Only & Structural (FR Y-9LP)", "Non-Bank Share (%)"): "{:.1f}",
        ("Subsidiary Roll-Up", "Bank Subs"): "{:.0f}",
        ("Subsidiary Roll-Up", "Max Child SCOR"): "{:.1f}",
    },
    na_rep="—",
)

st.dataframe(styled_bhc, use_container_width=True, hide_index=True)

if not bhc_df.empty:
    st.download_button(
        label="Download BHC Supervisory Screener (CSV)",
        data=bhc_df.to_csv(index=False).encode("utf-8"),
        file_name=f"bhc_supervisory_screener_{sel_q}.csv",
        mime="text/csv",
    )

with st.expander(
    "📖 Holding Company Supervisory Screener Glossary (LFI & RFI/C(D) Framework)",
    expanded=False,
):
    st.markdown(
        f"### {ICON_GEAR}Group 1: Consolidated Solvency &amp; Earnings (FR Y-9C)",
        unsafe_allow_html=True,
    )
    st.markdown(BHC_SCREENER_GROUP1_MD)
    st.divider()
    st.markdown(
        f"### {ICON_PULSE}Group 2: Parent-Only &amp; Structural Risk (FR Y-9LP)",
        unsafe_allow_html=True,
    )
    st.markdown(BHC_SCREENER_GROUP2_MD)
    st.divider()
    st.markdown(
        f"### {ICON_LAYERS}Group 3: Depository Subsidiary Roll-Up (RFI/C(D) 'D' Proxy)",
        unsafe_allow_html=True,
    )
    st.markdown(BHC_SCREENER_GROUP3_MD)
