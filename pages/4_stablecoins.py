"""Zone 1: Regulated USD Stablecoins & Bank-Issued Deposit Tokens."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.config.glossaries import STABLECOINS_DIRECTORY_MD
from src.data.db import run_query
from src.ui.charts import style_sla_chart
from src.ui.theme import (
    BLUE_GREY,
    CHARCOAL,
    ICON_CHAIN,
    ICON_DOLLAR,
    MED_DARK_BLUE,
    SLATE_BLUE,
    STEEL_BLUE,
)

st.markdown(
    f'<div class="sla-section-title">{ICON_CHAIN}Regulated USD Stablecoins &amp; '
    f'{ICON_DOLLAR}Bank-Issued Deposit Tokens</div>',
    unsafe_allow_html=True,
)

with st.expander("Issuing Banks, Trust Charters & Token Directory (Click to Expand)"):
    st.markdown(STABLECOINS_DIRECTORY_MD)

table_check = run_query(
    "SELECT name FROM sqlite_master WHERE type='table' AND name='stablecoin_metrics'"
)
if table_check.empty:
    st.info("No `stablecoin_metrics` table found yet. Run `2_build_database.py` to populate it.")
    st.stop()

st_df = run_query("SELECT * FROM stablecoin_metrics ORDER BY report_date ASC")
st_df["supply_billions"] = pd.to_numeric(st_df["circulating_balance"], errors="coerce") / 1e9

is_deposit_token = st_df["charter_type"].str.contains(
    "Deposit Token", case=False, na=False
) | st_df["symbol"].isin(["EREBOR", "ANCHORAGE", "CUSTODIA", "CUBI-CBIT", "JPMD", "CITI", "BNY"])

stablecoins_only = st_df[~is_deposit_token].copy()
deposit_tokens_only = st_df[is_deposit_token].copy()

bar_palette = [
    SLATE_BLUE, STEEL_BLUE, CHARCOAL, MED_DARK_BLUE,
    BLUE_GREY, "#5C85B5", "#37474F", "#607D8B",
]


def _render_token_section(df: pd.DataFrame, heading_html: str, chart_title: str, legend_lbl: str) -> None:
    st.markdown(heading_html, unsafe_allow_html=True)
    if df.empty:
        st.info("No records loaded yet for this category.")
        return

    latest_date = df["report_date"].max()
    latest = df[df["report_date"] == latest_date].copy()

    c1, c2, c3 = st.columns(3)
    c1.metric(f"Circulating Supply ({latest_date})", f"${latest['circulating_balance'].sum() / 1e9:,.2f} B")
    c2.metric("Quarterly Gross Issuances", f"+${latest['gross_issuances_qoq'].sum() / 1e9:,.2f} B")
    c3.metric("Quarterly Gross Redemptions", f"-${latest['gross_redemptions_qoq'].sum() / 1e9:,.2f} B")

    fig = px.bar(
        df,
        x="report_date",
        y="supply_billions",
        color="symbol",
        color_discrete_sequence=bar_palette,
        title=chart_title,
        labels={"supply_billions": "Circulating Supply ($B)", "report_date": "Quarter", "symbol": legend_lbl},
    )
    st.plotly_chart(style_sla_chart(fig), use_container_width=True)

    disp = latest[[
        "symbol", "issuer", "charter_type", "regulator",
        "circulating_balance", "gross_issuances_qoq", "gross_redemptions_qoq",
        "balance_growth_qoq", "balance_growth_yoy",
    ]].copy()
    disp["Circulating ($B)"] = (disp["circulating_balance"] / 1e9).round(2)
    disp["Issued QoQ ($B)"] = (disp["gross_issuances_qoq"] / 1e9).round(2)
    disp["Redeemed QoQ ($B)"] = (disp["gross_redemptions_qoq"] / 1e9).round(2)
    disp["QoQ Growth (%)"] = (disp["balance_growth_qoq"] * 100).round(1)
    disp["YoY Growth (%)"] = (disp["balance_growth_yoy"] * 100).round(1)

    st.dataframe(
        disp[[
            "symbol", "issuer", "charter_type", "regulator",
            "Circulating ($B)", "Issued QoQ ($B)", "Redeemed QoQ ($B)",
            "QoQ Growth (%)", "YoY Growth (%)",
        ]],
        use_container_width=True,
        hide_index=True,
    )


_render_token_section(
    stablecoins_only,
    f"### {ICON_DOLLAR}1. Regulated Payment Stablecoins (Trust & Bank Issuers)",
    "Regulated Payment Stablecoins: Quarter-End Circulating Balance ($ Billions)",
    "Stablecoin",
)
st.divider()
_render_token_section(
    deposit_tokens_only,
    f"### {ICON_CHAIN}2. Bank-Issued Deposit Tokens & Digital-Rail Charters",
    "Bank Deposit Tokens & Digital-Rail Charters: Quarter-End Balance ($ Billions)",
    "Institution / Token",
)
