"""Zone 2: Institution Dossier — Single-Bank 12-Quarter CAMELS Trajectory.

Structured as the dedicated entity-level workspace, ready to host Parent BHC
(FR Y-9C / Y-9LP) and Parent-to-Subsidiary Bridge sub-tabs in v2.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.config.chart_notes import CHART_NOTES
from src.config.thresholds import (
    ACL_NPL_FULL_COVERAGE,
    ALTMAN_Z_DISTRESS,
    ALTMAN_Z_SAFE,
    BANK_Z_THIN_CUSHION,
    BASEL_CET1_BUFFER,
    BASEL_TOTAL_RBC_WELL_CAP,
    CAMELS_Z_SEVERE,
    CAMELS_Z_WATCH,
    CD_CAP_GUIDANCE,
    CRE_3YR_GROWTH_GUIDANCE,
    CRE_CAP_GUIDANCE,
    CRE_CAP_WATCH,
    EFFICIENCY_STRONG,
    EFFICIENCY_WEAK,
    FHLB_ASSETS_WATCH,
    LIQUID_ASSETS_THIN,
    LTD_LOANED_UP,
    LTD_STRETCH,
    NCO_RATE_ELEVATED,
    NDFI_CAP_CONCENTRATION,
    NIB_CORE_BENCHMARK,
    NPA_TO_ASSETS_SEVERE,
    NPA_TO_ASSETS_WATCH,
    PCA_T1_LEV_UNDERCAP,
    PCA_T1_LEV_WELL_CAP,
    PPNR_STRONG,
    RES_DURATION_WATCH,
    ROA_BREAKEVEN,
    ROA_STRONG,
    ROLLING_NPL_Z_BREAK,
    ROLLING_UNINSURED_Z_RUN,
    ROLLING_UNINSURED_Z_SPIKE,
    ROTCE_HURDLE,
    ROTCE_STRONG,
    SCOR_PROXY_SEVERE,
    SCOR_PROXY_WATCH,
    TEXAS_RATIO_SEVERE,
    TEXAS_RATIO_WATCH,
    UNINSURED_DEP_SEVERE,
    UNRL_GL_CET1_FULL_EROSION,
    UNRL_GL_CET1_SEVERE,
    UNRL_GL_CET1_WATCH,
)
from src.data.db import get_metrics_columns, run_query, safe_col_sql
from src.ui.charts import plot_box, plot_multi_box, style_sla_chart
from src.ui.theme import (
    BORDER_GREY,
    CHARCOAL,
    ICON_GEAR,
    PASTEL_PRIMARY_PALETTE,
    SLATE_BLUE,
)

st.markdown(
    f'<div class="sla-section-title">{ICON_GEAR}Single-Bank 12-Quarter '
    "Troubled-Bank Surveillance &amp; Risk Portfolios</div>",
    unsafe_allow_html=True,
)

avail_cols = get_metrics_columns()

banks_list = run_query(
    "SELECT rssd_id, parent_rssd_id, bank_name, street_address, state, "
    "zip_code, cert_number, bank_name || ' (' || state || ' - Cert #' || "
    "COALESCE(CAST(CAST(cert_number AS INTEGER) AS TEXT), 'N/A') || ')' AS label "
    "FROM banks ORDER BY bank_name"
)
labels = banks_list["label"].tolist()

default_idx = 0
if (
    "selected_bank_label" in st.session_state
    and st.session_state["selected_bank_label"] in labels
):
    default_idx = labels.index(st.session_state["selected_bank_label"])

selected_label = st.selectbox("Search & Select Bank", labels, index=default_idx)
show_notes = st.toggle(
    "Show 'What This Unlocks' Chart Insights", value=True, key="t2_show_notes"
)
st.session_state["selected_bank_label"] = selected_label

bank_meta = banks_list.loc[banks_list["label"] == selected_label].iloc[0]
selected_rssd = int(bank_meta["rssd_id"])
parent_rssd = (
    int(bank_meta["parent_rssd_id"])
    if pd.notna(bank_meta["parent_rssd_id"]) and bank_meta["parent_rssd_id"] > 0
    else None
)

unrl_cet1_expr = safe_col_sql(
    avail_cols,
    "unrealized_gl_to_cet1",
    "unrealized_gl_to_cet1 * 100",
    "((afs_unrealized_gl + htm_unrealized_gl) / NULLIF(COALESCE(NULLIF(cet1_capital, 0), tier1_capital), 0)) * 100",
)

hist = run_query(
    f"""
    SELECT report_date,
           total_assets / 1000.0 AS assets_m,
           total_liabilities / 1000.0 AS liabilities_m,
           total_equity / 1000.0 AS equity_m,
           total_deposits / 1000.0 AS deposits_m,
           roa * 100 AS roa_pct,
           nim * 100 AS nim_pct,
           {safe_col_sql(avail_cols, "efficiency_ratio", "efficiency_ratio * 100")} AS efficiency_pct,
           {safe_col_sql(avail_cols, "cost_of_deposits", "cost_of_deposits * 100")} AS cod_pct,
           {safe_col_sql(avail_cols, "rotce", "rotce * 100")} AS rotce_pct,
           {safe_col_sql(avail_cols, "ppnr_to_assets", "ppnr_to_assets * 100")} AS ppnr_pct,
           {safe_col_sql(avail_cols, "fee_income_ratio", "fee_income_ratio * 100")} AS fee_inc_pct,
           {safe_col_sql(avail_cols, "operating_leverage_yoy", "operating_leverage_yoy * 100")} AS op_lev_pct,
           {safe_col_sql(avail_cols, "nib_to_deposits", "nib_to_deposits * 100")} AS nib_pct,
           loans_to_deposits * 100 AS ltd_pct,
           composite_camels_z,
           {safe_col_sql(avail_cols, "scor_proxy_score", "scor_proxy_score")} AS scor_proxy,
           z_hist_npl,
           z_hist_uninsured_qoq,
           cet1_ratio * 100 AS cet1_pct,
           {safe_col_sql(avail_cols, "adj_cet1_ratio", "adj_cet1_ratio * 100")} AS adj_cet1_pct,
           {safe_col_sql(avail_cols, "total_rbc_ratio", "total_rbc_ratio * 100")} AS total_rbc_pct,
           tier1_leverage_ratio * 100 AS leverage_pct,
           texas_ratio * 100 AS texas_pct,
           npa_to_assets * 100 AS npa_pct,
           {safe_col_sql(avail_cols, "nco_rate", "nco_rate * 100")} AS nco_pct,
           acl_coverage_ratio * 100 AS acl_cov_pct,
           uninsured_ratio * 100 AS uninsured_pct,
           uninsured_deposits / 1000.0 AS uninsured_m,
           liquid_assets / 1000.0 AS liquid_m,
           {safe_col_sql(avail_cols, "liquid_assets_ratio", "liquid_assets_ratio * 100")} AS liquid_ratio_pct,
           brokered_ratio * 100 AS brokered_pct,
           {safe_col_sql(avail_cols, "fhlb_to_assets", "fhlb_to_assets * 100")} AS fhlb_assets_pct,
           {safe_col_sql(avail_cols, "repos", "repos / 1000.0")} AS repos_m,
           {safe_col_sql(avail_cols, "reverse_repos", "reverse_repos / 1000.0")} AS rev_repos_m,
           cre_to_tier1_plus_acl * 100 AS cre_pct,
           {safe_col_sql(avail_cols, "cd_to_tier1_plus_acl", "cd_to_tier1_plus_acl * 100")} AS cd_pct,
           {safe_col_sql(avail_cols, "cre_growth_3yr", "cre_growth_3yr * 100")} AS cre_3yr_growth_pct,
           ndfi_loans / 1000.0 AS ndfi_m,
           {safe_col_sql(avail_cols, "ndfi_unused_commitments", "ndfi_unused_commitments / 1000.0")} AS ndfi_unused_m,
           {safe_col_sql(avail_cols, "ndfi_to_equity", "ndfi_to_equity * 100")} AS ndfi_equity_pct,
           {safe_col_sql(avail_cols, "ndfi_total_exp_to_cap", "ndfi_total_exp_to_cap * 100")} AS ndfi_tot_exp_cap_pct,
           {safe_col_sql(avail_cols, "ndfi_mortgage", "ndfi_mortgage / 1000.0")} AS ndfi_mortgage_m,
           {safe_col_sql(avail_cols, "ndfi_business", "ndfi_business / 1000.0")} AS ndfi_business_m,
           {safe_col_sql(avail_cols, "ndfi_pe", "ndfi_pe / 1000.0")} AS ndfi_pe_m,
           {safe_col_sql(avail_cols, "ndfi_consumer", "ndfi_consumer / 1000.0")} AS ndfi_consumer_m,
           {safe_col_sql(avail_cols, "ndfi_other", "ndfi_other / 1000.0")} AS ndfi_other_m,
           {safe_col_sql(avail_cols, "ndfi_unused_mortgage", "ndfi_unused_mortgage / 1000.0")} AS ndfi_u_mortgage_m,
           {safe_col_sql(avail_cols, "ndfi_unused_business", "ndfi_unused_business / 1000.0")} AS ndfi_u_business_m,
           {safe_col_sql(avail_cols, "ndfi_unused_pe", "ndfi_unused_pe / 1000.0")} AS ndfi_u_pe_m,
           {safe_col_sql(avail_cols, "ndfi_unused_consumer", "ndfi_unused_consumer / 1000.0")} AS ndfi_u_consumer_m,
           {safe_col_sql(avail_cols, "ndfi_unused_other", "ndfi_unused_other / 1000.0")} AS ndfi_u_other_m,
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

if hist.empty:
    st.info("No historical records found for this institution.")
    st.stop()

for col in hist.columns:
    if col != "report_date":
        hist[col] = pd.to_numeric(hist[col], errors="coerce").astype("float64")


def fmt_pct(val: float, decimals: int = 1) -> str:
    return f"{val:.{decimals}f}%" if pd.notna(val) else "N/A"


def metric_status(val: float, watch_fn, severe_fn) -> tuple[str, str]:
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
    full_addr = ", ".join(addr_parts + [city_st_zip]) if (addr_parts or city_st_zip) else "Address N/A"

    bhc_info_str = "Independent Institution (No Top-Tier BHC)"
    bhc_latest_row = None
    if parent_rssd:
        bhc_tables = run_query(
            "SELECT name FROM sqlite_master WHERE type='table' "
            "AND name IN ('holding_companies', 'bhc_quarterly_metrics')"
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
                    f"**{b['bhc_name'] or 'Parent BHC'}** (RSSD #{parent_rssd}{tkr}{lei}{prm}{cik})"
                )
            else:
                bhc_info_str = f"Parent BHC RSSD #{parent_rssd}"
        else:
            bhc_info_str = f"Parent BHC RSSD #{parent_rssd}"

        if "bhc_quarterly_metrics" in bhc_tables:
            bhc_q = run_query(
                "SELECT * FROM bhc_quarterly_metrics WHERE parent_rssd_id = ? "
                "ORDER BY report_date DESC LIMIT 1",
                (parent_rssd,),
            )
            if not bhc_q.empty:
                bhc_latest_row = bhc_q.iloc[0]

    cert_disp = int(float(bank_meta["cert_number"])) if pd.notna(bank_meta["cert_number"]) else "N/A"
    st.markdown(
        f"**Institution:** {bank_meta['bank_name']} &nbsp;|&nbsp; **FDIC Cert:** #{cert_disp}"
        f" &nbsp;|&nbsp; **RSSD ID:** {selected_rssd} &nbsp;|&nbsp; **Address:** {full_addr}\n\n"
        f"**Parent Holding Company:** {bhc_info_str}"
    )

    st.markdown(
        f'<div class="sla-focal-label">5 Key Troubled-Bank Indicators ({latest["report_date"]})</div>',
        unsafe_allow_html=True,
    )
    t1, t2, t3, t4, t5 = st.columns(5)

    tx_lbl, tx_col = metric_status(latest["texas_pct"], lambda x: x > TEXAS_RATIO_WATCH, lambda x: x > TEXAS_RATIO_SEVERE)
    t1.metric("1. Texas Ratio", fmt_pct(latest["texas_pct"], 1), tx_lbl, delta_color=tx_col)

    lev_lbl, lev_col = metric_status(latest["leverage_pct"], lambda x: x < PCA_T1_LEV_WELL_CAP, lambda x: x < PCA_T1_LEV_UNDERCAP)
    t2.metric("2. Tier 1 Leverage", fmt_pct(latest["leverage_pct"], 2), lev_lbl, delta_color=lev_col)

    npa_lbl, npa_col = metric_status(latest["npa_pct"], lambda x: x > NPA_TO_ASSETS_WATCH, lambda x: x > NPA_TO_ASSETS_SEVERE)
    t3.metric("3. Noncurrent / Assets", fmt_pct(latest["npa_pct"], 2), npa_lbl, delta_color=npa_col)

    cre_lbl, cre_col = metric_status(latest["cre_pct"], lambda x: x > CRE_CAP_WATCH, lambda x: x > CRE_CAP_GUIDANCE)
    t4.metric("4. CRE / Capital", fmt_pct(latest["cre_pct"], 0), cre_lbl, delta_color=cre_col)

    unrl_lbl, unrl_col = metric_status(latest["unrl_gl_cet1_pct"], lambda x: x < UNRL_GL_CET1_WATCH, lambda x: x < UNRL_GL_CET1_SEVERE)
    t5.metric("5. Unrl G/L / CET1", fmt_pct(latest["unrl_gl_cet1_pct"], 1), unrl_lbl, delta_color=unrl_col)

    scor_val = latest.get("scor_proxy", float("nan"))
    scor_lbl, scor_col = metric_status(scor_val, lambda x: x >= SCOR_PROXY_WATCH, lambda x: x >= SCOR_PROXY_SEVERE)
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
            f"Consolidated Parent Holding Company (FR Y-9C — {bhc_latest_row['report_date']}): "
            f"Assets ${bhc_latest_row['total_assets']/1e6:,.2f}B | "
            f"CET1 {bhc_latest_row['cet1_ratio']*100:.2f}% | "
            f"Tier 1 Lev {bhc_latest_row['tier1_leverage_ratio']*100:.2f}% | "
            f"Texas Ratio {bhc_latest_row['texas_ratio']*100:.1f}% | "
            f"Bank Z-Score {bhc_latest_row['bank_z_score']:.1f}"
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
            labels={"value": "Percentage (%)", "report_date": "Quarter", "variable": "Metric"},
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
            y=["Total Assets ($M)", "Total Liabilities ($M)", "Total Deposits ($M)", "Total Equity ($M)"],
            markers=True,
            color_discrete_sequence=PASTEL_PRIMARY_PALETTE[:4],
            title="Balance Sheet Trajectory ($ Millions)",
            labels={"value": "$ Millions", "report_date": "Quarter", "variable": "Component"},
        )
        fig_bs.update_traces(line=dict(width=3), marker=dict(size=7))
        st.plotly_chart(style_sla_chart(fig_bs), use_container_width=True)
        if show_notes:
            st.caption(f"💡 {CHART_NOTES['overview_bs']}")

# SUB-TAB 2: C — CAPITAL ADEQUACY & SOLVENCY SCORES
with sub_c:
    plot_multi_box(
        hist,
        {
            "total_rbc_pct": "Total Risk-Based Capital (%)",
            "cet1_pct": "Reported CET1 (%)",
            "adj_cet1_pct": "Adjusted CET1 (incl. Unrl G/L, %)",
            "leverage_pct": "Tier 1 Leverage (%)",
        },
        "Regulatory Capital Stack (%)",
        "Ratio (%)",
        refs=[
            (BASEL_TOTAL_RBC_WELL_CAP, "10% Well-Cap Total RBC", "dot", SLATE_BLUE),
            (BASEL_CET1_BUFFER, "7% CET1 + Buffer", "dash", CHARCOAL),
            (PCA_T1_LEV_UNDERCAP, "4% PCA Leverage Floor", "dash", "#B91C1C"),
        ],
        note=CHART_NOTES["cap_stack"],
        show_notes=show_notes,
    )

    r2c1, r2c2 = st.columns(2)
    with r2c1:
        plot_box(
            hist, "scor_proxy", "FDIC SCOR Proxy — 12-Factor Downgrade Risk Index (0–100)",
            "SCOR Proxy", PASTEL_PRIMARY_PALETTE[1],
            [
                (SCOR_PROXY_WATCH, "50.0 Watch Threshold", "dash", SLATE_BLUE),
                (SCOR_PROXY_SEVERE, "75.0 High Downgrade Risk", "dot", "#B91C1C"),
            ],
            note=CHART_NOTES["scor_proxy"], show_notes=show_notes,
        )
    with r2c2:
        plot_box(
            hist, "composite_camels_z", "Composite CAMELS Z-Score (Peer Multi-Factor)",
            "Composite Z", PASTEL_PRIMARY_PALETTE[0],
            [
                (CAMELS_Z_WATCH, "+1.50 Severe Outlier", "dash", SLATE_BLUE),
                (CAMELS_Z_SEVERE, "+2.00 Acute Distress", "dot", CHARCOAL),
            ],
            note=CHART_NOTES["camels_z"], show_notes=show_notes,
        )

    r3c1, r3c2 = st.columns(2)
    with r3c1:
        plot_box(
            hist, "bank_z_score", "Bank Z-Score (Distance to Default)",
            "Bank Z-Score", PASTEL_PRIMARY_PALETTE[3],
            [(BANK_Z_THIN_CUSHION, "< 10.0 Thin Cushion", "dash", CHARCOAL)],
            note=CHART_NOTES["bank_z"], show_notes=show_notes,
        )
    with r3c2:
        plot_box(
            hist, "altman_z_prime", "Modified Altman Z''-Score",
            "Altman Z''", PASTEL_PRIMARY_PALETTE[2],
            [
                (ALTMAN_Z_SAFE, "2.60 Safe Zone", "dash", SLATE_BLUE),
                (ALTMAN_Z_DISTRESS, "1.10 Distress Zone", "dot", CHARCOAL),
            ],
            note=CHART_NOTES["altman_z"], show_notes=show_notes,
        )

# SUB-TAB 3: A — ASSET QUALITY & CRE CONCENTRATIONS
with sub_a:
    a_comb1, a_comb2 = st.columns(2)
    with a_comb1:
        plot_multi_box(
            hist,
            {"cre_pct": "Total CRE / (Tier 1 + ACL) (%)", "cd_pct": "C&D / (Tier 1 + ACL) (%)"},
            "CRE & Construction Concentration (% of Tier 1 + ACL)",
            "% of Tier 1 + ACL",
            refs=[
                (CRE_CAP_GUIDANCE, "300% CRE Guidance", "dash", "#B91C1C"),
                (CD_CAP_GUIDANCE, "100% C&D Guidance", "dot", CHARCOAL),
            ],
            note=CHART_NOTES["cre_cd"], show_notes=show_notes,
        )
    with a_comb2:
        plot_multi_box(
            hist,
            {"npa_pct": "Noncurrent Assets / Total Assets (%)", "nco_pct": "Annualized Net Charge-Offs (%)"},
            "Problem Assets vs. Realized Charge-Offs (%)",
            "Rate (%)",
            refs=[
                (NPA_TO_ASSETS_WATCH, "2.0% NPA Stress", "dash", CHARCOAL),
                (NCO_RATE_ELEVATED, "1.0% Elevated NCO", "dot", "#B91C1C"),
            ],
            note=CHART_NOTES["npa_nco"], show_notes=show_notes,
        )

    cr1c1, cr1c2 = st.columns(2)
    with cr1c1:
        plot_box(
            hist, "texas_pct", "Texas Ratio (%) — Tangible Equity + ACL",
            "Texas Ratio (%)", PASTEL_PRIMARY_PALETTE[1],
            [
                (TEXAS_RATIO_WATCH, "50% Elevated Strain", "dash", SLATE_BLUE),
                (TEXAS_RATIO_SEVERE, "100% High Failure Risk", "dot", CHARCOAL),
            ],
            note=CHART_NOTES["texas_ratio"], show_notes=show_notes,
        )
    with cr1c2:
        plot_box(
            hist, "acl_cov_pct", "Allowance for Credit Losses (ACL) / NPLs (%)",
            "ACL / NPL (%)", PASTEL_PRIMARY_PALETTE[4],
            [(ACL_NPL_FULL_COVERAGE, "100% Full Reserve Coverage", "dash", SLATE_BLUE)],
            note=CHART_NOTES["acl_npl"], show_notes=show_notes,
        )

    cr2c1, cr2c2 = st.columns(2)
    with cr2c1:
        plot_box(
            hist, "cre_3yr_growth_pct", "3-Year (12Q) CRE Loan Growth (%)",
            "3Y CRE Growth (%)", PASTEL_PRIMARY_PALETTE[0],
            [(CRE_3YR_GROWTH_GUIDANCE, "50% FIL-104-2006 Rapid Growth", "dash", CHARCOAL)],
            note=CHART_NOTES["cre_growth_3y"], show_notes=show_notes,
        )
    with cr2c2:
        plot_box(
            hist, "z_hist_npl", "12-Quarter Rolling NPL Z-Score",
            "Rolling Z (SD)", PASTEL_PRIMARY_PALETTE[1],
            [(ROLLING_NPL_Z_BREAK, "+2.00 SD Credit Break", "dash", CHARCOAL)],
            note=CHART_NOTES["npl_z"], show_notes=show_notes,
        )

    cr5c1, cr5c2 = st.columns(2)
    with cr5c1:
        plot_multi_box(
            hist,
            {"ndfi_m": "Funded NDFI Loans ($M)", "ndfi_unused_m": "Unused NDFI Commitments ($M)"},
            "NDFI Funded Loans vs. Unused Commitments ($ Millions)",
            "$ Millions",
            note=CHART_NOTES["ndfi_vol"], show_notes=show_notes,
        )
    with cr5c2:
        plot_box(
            hist, "ndfi_cap_pct", "NDFI Loans / (Tier 1 Capital + ACL) (%)",
            "NDFI / Cap (%)", PASTEL_PRIMARY_PALETTE[1],
            [(NDFI_CAP_CONCENTRATION, "100% Capital Concentration", "dash", CHARCOAL)],
            note=CHART_NOTES["ndfi_cap"], show_notes=show_notes,
        )

    ndfi_view = st.radio(
        "NDFI Breakdown View ($ Millions)",
        ["Funded Loans", "Unused Commitments", "Total Exposure (Funded + Unused)"],
        horizontal=True,
        key="t2_ndfi_view",
    )
    funded_cols = ["ndfi_mortgage_m", "ndfi_business_m", "ndfi_pe_m", "ndfi_consumer_m", "ndfi_other_m"]
    unused_cols = ["ndfi_u_mortgage_m", "ndfi_u_business_m", "ndfi_u_pe_m", "ndfi_u_consumer_m", "ndfi_u_other_m"]
    type_labels = ["Mortgage NDFI ($M)", "Business NDFI ($M)", "Pvt. Equity NDFI ($M)", "Consumer NDFI ($M)", "Other NDFI ($M)"]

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
            f"**NDFI {ndfi_view} by Type ($ Millions):** Disaggregated Schedule RC-C Memo 10 (`PV05`–`PV09`) "
            "and RC-L Item 1.e.(3) (`PV12`–`PV16`) are reported starting Q4 2024 by banks with ≥ $10B in assets."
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
            plot_df, x="report_date", y=type_labels, markers=True,
            color_discrete_sequence=PASTEL_PRIMARY_PALETTE,
            title=f"NDFI {ndfi_view} by Type ($ Millions){suffix}",
            labels={"value": "$ Millions", "report_date": "Quarter", "variable": "NDFI Type"},
        )
        fig_ndfi_mix.update_traces(line=dict(width=3), marker=dict(size=7))
        st.plotly_chart(style_sla_chart(fig_ndfi_mix), use_container_width=True)
        if show_notes:
            st.caption(f"💡 {CHART_NOTES['ndfi_mix']}")

# SUB-TAB 4: E — EARNINGS & EFFICIENCY
with sub_e:
    e_comb1, e_comb2 = st.columns(2)
    with e_comb1:
        plot_multi_box(
            hist, {"ppnr_pct": "PPNR / Assets (%)", "roa_pct": "Annualized ROA (%)"},
            "Core Earnings Waterfall: PPNR vs. ROA (% of Assets)", "% of Assets",
            refs=[
                (PPNR_STRONG, "1.5% Strong PPNR", "dot", SLATE_BLUE),
                (ROA_STRONG, "1.0% Strong ROA", "dash", CHARCOAL),
                (ROA_BREAKEVEN, "0% Breakeven", "dot", "#B91C1C"),
            ],
            note=CHART_NOTES["ppnr_roa"], show_notes=show_notes,
        )
    with e_comb2:
        plot_multi_box(
            hist, {"nim_pct": "Annualized NIM (%)", "cod_pct": "Cost of Deposits (%)"},
            "Spread vs. Funding Cost: NIM & Cost of Deposits (%)", "Rate (%)",
            note=CHART_NOTES["nim_cod"], show_notes=show_notes,
        )

    e2c1, e2c2 = st.columns(2)
    with e2c1:
        plot_box(
            hist, "rotce_pct", "Return on Tangible Common Equity — ROTCE (%)",
            "ROTCE (%)", PASTEL_PRIMARY_PALETTE[3],
            [
                (ROTCE_STRONG, "12% Strong Franchise", "dash", SLATE_BLUE),
                (ROTCE_HURDLE, "8% Cost-of-Equity Hurdle", "dot", CHARCOAL),
                (0.0, "0% Breakeven", "dot", "#B91C1C"),
            ],
            note=CHART_NOTES["rotce"], show_notes=show_notes,
        )
    with e2c2:
        plot_box(
            hist, "efficiency_pct", "Efficiency Ratio (%) — Noninterest Expense / Total Revenue",
            "Efficiency Ratio (%)", PASTEL_PRIMARY_PALETTE[2],
            [
                (EFFICIENCY_STRONG, "65% Strong Benchmark", "dash", SLATE_BLUE),
                (EFFICIENCY_WEAK, "80% Weak Operating Efficiency", "dot", "#B91C1C"),
            ],
            note=CHART_NOTES["efficiency"], show_notes=show_notes,
        )

    e3c1, e3c2 = st.columns(2)
    with e3c1:
        plot_box(
            hist, "fee_inc_pct", "Fee Income Mix — Noninterest Income / Total Revenue (%)",
            "Fee Income (%)", PASTEL_PRIMARY_PALETTE[4],
            note=CHART_NOTES["fee_inc"], show_notes=show_notes,
        )
    with e3c2:
        plot_box(
            hist, "op_lev_pct", "Operating Leverage YoY (Rev Growth - Exp Growth, %)",
            "Operating Leverage (%)", PASTEL_PRIMARY_PALETTE[2],
            [(0.0, "0% Positive Leverage Line", "dash", CHARCOAL)],
            note=CHART_NOTES["op_lev"], show_notes=show_notes,
        )

# SUB-TAB 5: L — LIQUIDITY & FUNDING
with sub_l:
    l_comb1, l_comb2 = st.columns(2)
    with l_comb1:
        plot_multi_box(
            hist,
            {
                "uninsured_pct": "Uninsured Deposits (%)",
                "nib_pct": "Non-Interest-Bearing (NIB) (%)",
                "brokered_pct": "Brokered Deposits (%)",
            },
            "Deposit Franchise & Stability (% of Total Deposits)", "% of Deposits",
            refs=[
                (UNINSURED_DEP_SEVERE, "50% High Uninsured", "dash", "#B91C1C"),
                (NIB_CORE_BENCHMARK, "20% NIB Core Benchmark", "dot", SLATE_BLUE),
            ],
            note=CHART_NOTES["dep_franchise"], show_notes=show_notes,
        )
    with l_comb2:
        plot_multi_box(
            hist,
            {"liquid_ratio_pct": "Liquid Assets / Assets (%)", "fhlb_assets_pct": "FHLB Advances / Assets (%)"},
            "Liquidity Cushion vs. FHLB Borrowing (% of Assets)", "% of Assets",
            refs=[
                (FHLB_ASSETS_WATCH, "15% FHLB Watch", "dash", "#B91C1C"),
                (LIQUID_ASSETS_THIN, "12% Thin Liquidity", "dot", CHARCOAL),
            ],
            note=CHART_NOTES["liq_fhlb"], show_notes=show_notes,
        )

    l2c1, l2c2 = st.columns(2)
    with l2c1:
        plot_multi_box(
            hist,
            {"uninsured_m": "Uninsured Deposits ($M)", "liquid_m": "Liquid Assets ($M)"},
            "Uninsured Deposits vs. Liquid Assets ($ Millions)", "$ Millions",
            note=CHART_NOTES["unins_vs_liq"], show_notes=show_notes,
        )
    with l2c2:
        plot_box(
            hist, "ltd_pct", "Loans-to-Deposits Ratio (%)",
            "Loans / Deposits (%)", PASTEL_PRIMARY_PALETTE[2],
            [
                (LTD_STRETCH, "90% Funding Stretch", "dash", SLATE_BLUE),
                (LTD_LOANED_UP, "100% Fully Loaned-Up", "dot", CHARCOAL),
            ],
            note=CHART_NOTES["ltd"], show_notes=show_notes,
        )

    l3c1, l3c2 = st.columns(2)
    with l3c1:
        plot_box(
            hist, "z_hist_uninsured_qoq", "12Q Rolling Uninsured Deposit Growth Z-Score",
            "Rolling Z (SD)", PASTEL_PRIMARY_PALETTE[0],
            [
                (ROLLING_UNINSURED_Z_SPIKE, "+2.0 SD Inflow Spike", "dash", SLATE_BLUE),
                (ROLLING_UNINSURED_Z_RUN, "-2.0 SD Run Outflow", "dot", CHARCOAL),
            ],
            note=CHART_NOTES["unins_z"], show_notes=show_notes,
        )
    with l3c2:
        plot_multi_box(
            hist,
            {"repos_m": "Repos / Liabilities ($M)", "rev_repos_m": "Reverse Repos / Assets ($M)"},
            "Repurchase & Reverse Repurchase Agreements ($ Millions)", "$ Millions",
            note=CHART_NOTES["repos"], show_notes=show_notes,
        )

# SUB-TAB 6: S — SENSITIVITY TO MARKET RISK
with sub_s:
    s1c1, s1c2 = st.columns(2)
    with s1c1:
        plot_multi_box(
            hist,
            {"afs_gl_m": "AFS Unrealized G/L ($M)", "htm_gl_m": "HTM Unrealized G/L ($M)"},
            "Unrealized AFS & HTM Securities Gain/Loss ($ Millions)", "Unrealized G/L ($M)",
            refs=[(0.0, "Zero Line", "dash", CHARCOAL)],
            note=CHART_NOTES["unrl_dollars"], show_notes=show_notes,
        )
    with s1c2:
        plot_box(
            hist, "unrl_gl_cet1_pct", "Combined AFS + HTM Unrealized G/L (% of CET1 Capital)",
            "% of CET1 Capital", PASTEL_PRIMARY_PALETTE[4],
            [
                (UNRL_GL_CET1_WATCH, "-25% AOCI Watch", "dash", SLATE_BLUE),
                (UNRL_GL_CET1_SEVERE, "-50% Severe Capital Drag", "dot", CHARCOAL),
                (UNRL_GL_CET1_FULL_EROSION, "-100% Full CET1 Erosion", "dot", "#B91C1C"),
            ],
            note=CHART_NOTES["unrl_cet1"], show_notes=show_notes,
        )

    plot_multi_box(
        hist,
        {"res_1_4_pct": "1–4 Family Residential Mortgages (% Assets)", "rmbs_pct": "RMBS (% Assets)"},
        "Long-Duration Residential Exposure (% of Total Assets)", "% of Assets",
        refs=[(RES_DURATION_WATCH, "25% Extension-Risk Watch", "dash", CHARCOAL)],
        note=CHART_NOTES["res_duration"], show_notes=show_notes,
    )
