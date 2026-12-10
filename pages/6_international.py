"""Zone 1: International Payments, Trade Finance & Correspondent Banking."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.config.glossaries import INTERNATIONAL_GLOSSARY_MD
from src.config.thresholds import (
    ASSET_TIER_LARGE_MIN_M,
    ASSET_TIER_REGIONAL_MIN_M,
    TIER_ORDER,
)
from src.data.db import (
    get_available_quarters,
    get_metrics_columns,
    run_query,
    safe_col_sql,
)
from src.ui.charts import plot_multi_box, style_sla_chart
from src.ui.theme import ICON_GLOBE, PASTEL_PRIMARY_PALETTE

st.markdown(
    f'<div class="sla-section-title">{ICON_GLOBE}International Payments, Trade Finance &amp; Correspondent Banking</div>',
    unsafe_allow_html=True,
)
st.caption(
    "Triangulates FFIEC Call Report data across 4 pillars: Trade Finance (Schedule RC-L), "
    "Cross-Border Corporate & Sovereign Lending (Schedule RC-C), Correspondent Nostro/Vostro & "
    "Foreign Offices (Schedules RC, RC-A, RC-E), and Annual Retail Remittances (Schedule RC-M)."
)

quarters = get_available_quarters()
avail_cols = get_metrics_columns()

t5_c1, t5_c2, t5_c3, t5_c4 = st.columns(4)
with t5_c1:
    t5_q = st.selectbox("Reporting Quarter", quarters, index=0, key="t5_q")
with t5_c2:
    t5_tier = st.selectbox("Asset Tier", ["All Tiers"] + TIER_ORDER, index=0, key="t5_tier")
with t5_c3:
    t5_min_intl_m = st.number_input("Min Trade LC or Intl Exposure ($M)", min_value=0, value=10, step=10, key="t5_min")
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
t5_params: list[object] = [t5_q, t5_min_intl_m]
if t5_tier != "All Tiers" and "asset_tier" in avail_cols:
    t5_tier_clause = "AND m.asset_tier = ?"
    t5_params.append(t5_tier)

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
        {safe_col_sql(avail_cols, "comm_lc", "ROUND(m.comm_lc / 1000.0, 1)")} AS "Comm LCs ($M)",
        {safe_col_sql(avail_cols, "total_trade_lc", "ROUND(m.total_trade_lc / 1000.0, 1)")} AS "Total Trade LCs ($M)",
        {safe_col_sql(avail_cols, "trade_lc_to_loans", "ROUND(m.trade_lc_to_loans * 100, 2)")} AS "Trade LC / Loans (%)",
        {safe_col_sql(avail_cols, "total_intl_loans", "ROUND(m.total_intl_loans / 1000.0, 1)")} AS "Intl Loans ($M)",
        {safe_col_sql(avail_cols, "fgn_office_deposits", "ROUND(m.fgn_office_deposits / 1000.0, 1)")} AS "Fgn Office Dep ($M)",
        {safe_col_sql(avail_cols, "fgn_deposits_to_total", "ROUND(m.fgn_deposits_to_total * 100, 2)")} AS "Fgn Dep (%)",
        {safe_col_sql(avail_cols, "total_vostro_deposits", "ROUND(m.total_vostro_deposits / 1000.0, 1)")} AS "Vostro Dep ($M)",
        {safe_col_sql(avail_cols, "vostro_to_deposits", "ROUND(m.vostro_to_deposits * 100, 2)")} AS "Vostro (%)",
        {safe_col_sql(avail_cols, "due_from_fgn_banks", "ROUND(m.due_from_fgn_banks / 1000.0, 1)")} AS "Nostro ($M)",
        {safe_col_sql(avail_cols, "intl_remit_value_latest", "ROUND(m.intl_remit_value_latest / 1000.0, 1)")} AS "Remit Value ($M)",
        {safe_col_sql(avail_cols, "intl_remit_count_latest", "m.intl_remit_count_latest")} AS "Remit Count"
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
    st.dataframe(t5_disp.style.format(t5_fmt, na_rep="—"), use_container_width=True, hide_index=True)

    sc_df = intl_df.copy()
    sc_df["Cross-Border Funding (%)"] = sc_df["Fgn Dep (%)"].fillna(0) + sc_df["Vostro (%)"].fillna(0)
    sc_df = sc_df[
        (sc_df["Trade LC / Loans (%)"].fillna(0) > 0) | (sc_df["Cross-Border Funding (%)"] > 0)
    ]

    tier_buckets = [
        ("Large / G-SIB Banks (≥ $100B)", sc_df[sc_df["Assets ($M)"] >= ASSET_TIER_LARGE_MIN_M].head(50), PASTEL_PRIMARY_PALETTE[0]),
        ("Regional Banks ($10B – $100B)", sc_df[(sc_df["Assets ($M)"] >= ASSET_TIER_REGIONAL_MIN_M) & (sc_df["Assets ($M)"] < ASSET_TIER_LARGE_MIN_M)].head(50), PASTEL_PRIMARY_PALETTE[3]),
        ("Community Banks (< $10B)", sc_df[sc_df["Assets ($M)"] < ASSET_TIER_REGIONAL_MIN_M].head(50), PASTEL_PRIMARY_PALETTE[2]),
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

    st.markdown("---")
    intl_df["_label"] = (
        intl_df["Bank Name"]
        + " ("
        + intl_df["State"].fillna("")
        + " - Cert #"
        + intl_df["FDIC Cert"].apply(lambda x: str(int(x)) if pd.notna(x) else "N/A")
        + ")"
    )
    t5_sel = st.selectbox(
        "12-Quarter International Drilldown — Select Bank",
        intl_df["_label"].tolist(),
        key="t5_bank",
    )
    t5_rssd = int(intl_df.loc[intl_df["_label"] == t5_sel, "_rssd_id"].iloc[0])

    t5_hist = run_query(
        f"""
        SELECT report_date,
               {safe_col_sql(avail_cols, "comm_lc", "comm_lc / 1000.0")} AS comm_lc_m,
               {safe_col_sql(avail_cols, "fin_standby_lc", "fin_standby_lc / 1000.0")} AS fin_lc_m,
               {safe_col_sql(avail_cols, "perf_standby_lc", "perf_standby_lc / 1000.0")} AS perf_lc_m,
               {safe_col_sql(avail_cols, "ci_loans_non_us", "ci_loans_non_us / 1000.0")} AS ci_non_us_m,
               {safe_col_sql(avail_cols, "loans_fgn_govt", "loans_fgn_govt / 1000.0")} AS fgn_govt_m,
               {safe_col_sql(avail_cols, "fgn_office_deposits", "fgn_office_deposits / 1000.0")} AS fgn_dep_m,
               {safe_col_sql(avail_cols, "total_vostro_deposits", "total_vostro_deposits / 1000.0")} AS vostro_m,
               {safe_col_sql(avail_cols, "due_from_fgn_banks", "due_from_fgn_banks / 1000.0")} AS nostro_m
        FROM quarterly_metrics
        WHERE rssd_id = ?
        ORDER BY report_date ASC
        """,
        (t5_rssd,),
    )

    if not t5_hist.empty:
        for col in t5_hist.columns:
            if col != "report_date":
                t5_hist[col] = pd.to_numeric(t5_hist[col], errors="coerce").astype("float64")

        d1, d2 = st.columns(2)
        with d1:
            plot_multi_box(
                t5_hist,
                {
                    "comm_lc_m": "Commercial LCs ($M)",
                    "fin_lc_m": "Financial Standby LCs ($M)",
                    "perf_lc_m": "Performance Standby LCs ($M)",
                    "ci_non_us_m": "Non-US C&I Loans ($M)",
                    "fgn_govt_m": "Foreign Govt Loans ($M)",
                },
                "Trade Finance & Cross-Border Lending ($ Millions)",
                "$ Millions",
                show_notes=False,
            )
        with d2:
            plot_multi_box(
                t5_hist,
                {
                    "fgn_dep_m": "Foreign Office Deposits ($M)",
                    "vostro_m": "Vostro Deposits (Fgn Banks & Govts, $M)",
                    "nostro_m": "Nostro (Due From Fgn Banks, $M)",
                },
                "Correspondent Banking & Foreign Deposits ($ Millions)",
                "$ Millions",
                show_notes=False,
            )

with st.expander("📖 International & Trade Finance Glossary (4 Call Report Pillars)", expanded=False):
    st.markdown(INTERNATIONAL_GLOSSARY_MD)
