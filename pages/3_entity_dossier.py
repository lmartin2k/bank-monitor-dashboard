"""Zone 3: Unified Institution Dossier (Parent BHC & Bank Subsidiary 12Q).

Provides a single unified search bar indexing every Bank Holding Company
(FR Y-9C / FR Y-9LP) and every FDIC-insured Bank Subsidiary (Call Reports),
automatically resolving the full corporate family across:
  1. Single-Bank Holding Companies (1 BHC -> 1 Bank)
  2. Multi-Bank Holding Companies (1 BHC -> 2+ Banks, with Child Roster)
  3. Independent Depository Institutions (No Top-Tier BHC)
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
    DOUBLE_LEVERAGE_SEVERE,
    DOUBLE_LEVERAGE_WATCH,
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
    PARENT_CASH_RUNWAY_SEVERE,
    PARENT_CASH_RUNWAY_WATCH,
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
    ICON_BANK,
    ICON_GEAR,
    ICON_LAYERS,
    PASTEL_PRIMARY_PALETTE,
    SLATE_BLUE,
)

st.markdown(
    f'<div class="sla-section-title">{ICON_GEAR}Institution Dossier — '
    "Parent Holding Company (FR Y-9C / Y-9LP) &amp; Bank Subsidiary 12Q</div>",
    unsafe_allow_html=True,
)

avail_cols = get_metrics_columns()
existing_tables = set(
    run_query("SELECT name FROM sqlite_master WHERE type='table'")["name"].tolist()
)
has_bhc_master = "holding_companies" in existing_tables
has_bhc_metrics = "bhc_quarterly_metrics" in existing_tables
bhc_cols: set[str] = (
    set(run_query("PRAGMA table_info(bhc_quarterly_metrics)")["name"].tolist())
    if has_bhc_metrics
    else set()
)

# ==========================================
# SINGLE UNIFIED ENTITY SEARCH (BHCs + BANKS)
# ==========================================
banks_list = run_query(
    "SELECT rssd_id, parent_rssd_id, bank_name, street_address, state, "
    "zip_code, cert_number, bank_name || ' (' || COALESCE(state, '') || ' - Cert #' || "
    "COALESCE(CAST(CAST(cert_number AS INTEGER) AS TEXT), 'N/A') || ')' AS label "
    "FROM banks ORDER BY bank_name"
)
banks_list["rssd_id"] = pd.to_numeric(banks_list["rssd_id"], errors="coerce")
banks_list["parent_rssd_id"] = pd.to_numeric(banks_list["parent_rssd_id"], errors="coerce")

# Assemble unified BHC directory from holding_companies UNION bhc_quarterly_metrics UNION banks
bhc_records: dict[int, dict[str, object]] = {}
if has_bhc_master:
    hc_df = run_query(
        "SELECT parent_rssd_id, bhc_name, bhc_state, ticker, lei, sec_cik, permco "
        "FROM holding_companies"
    )
    hc_df["parent_rssd_id"] = pd.to_numeric(hc_df["parent_rssd_id"], errors="coerce")
    for _, row in hc_df.dropna(subset=["parent_rssd_id"]).iterrows():
        pid = int(row["parent_rssd_id"])
        if pid > 0:
            bhc_records[pid] = {
                "parent_rssd_id": pid,
                "bhc_name": str(row["bhc_name"]).strip() if pd.notna(row["bhc_name"]) else None,
                "ticker": str(row["ticker"]).strip() if pd.notna(row["ticker"]) else None,
                "lei": row["lei"],
                "sec_cik": row["sec_cik"],
                "permco": row["permco"],
            }

if has_bhc_metrics:
    bm_ids = run_query("SELECT DISTINCT parent_rssd_id FROM bhc_quarterly_metrics")
    bm_ids["parent_rssd_id"] = pd.to_numeric(bm_ids["parent_rssd_id"], errors="coerce")
    for pid_raw in bm_ids["parent_rssd_id"].dropna():
        pid = int(pid_raw)
        if pid > 0 and pid not in bhc_records:
            bhc_records[pid] = {
                "parent_rssd_id": pid,
                "bhc_name": None,
                "ticker": None,
                "lei": None,
                "sec_cik": None,
                "permco": None,
            }

for pid_raw in banks_list["parent_rssd_id"].dropna().unique():
    pid = int(pid_raw)
    if pid > 0 and pid not in bhc_records:
        bhc_records[pid] = {
            "parent_rssd_id": pid,
            "bhc_name": None,
            "ticker": None,
            "lei": None,
            "sec_cik": None,
            "permco": None,
        }

# Build unified searchable index: {display_label: (entity_type, parent_rssd_id, bank_rssd_id)}
entity_lookup: dict[str, tuple[str, int | None, int | None]] = {}

bhc_sorted = sorted(
    bhc_records.values(),
    key=lambda r: (r["bhc_name"] is None, str(r["bhc_name"] or f"RSSD {r['parent_rssd_id']}")),
)
for rec in bhc_sorted:
    pid = int(rec["parent_rssd_id"])
    name = rec["bhc_name"] or f"Parent BHC #{pid}"
    tkr_str = f" [{rec['ticker']}]" if rec["ticker"] else ""
    lbl = f"🏢 BHC  | {name}{tkr_str} (RSSD #{pid})"
    entity_lookup[lbl] = ("BHC", pid, None)

for _, row in banks_list.iterrows():
    rid = int(row["rssd_id"])
    pid = (
        int(row["parent_rssd_id"])
        if pd.notna(row["parent_rssd_id"]) and row["parent_rssd_id"] > 0
        else None
    )
    lbl = f"🏦 Bank | {row['label']}"
    entity_lookup[lbl] = ("BANK", pid, rid)

all_labels = list(entity_lookup.keys())
if not all_labels:
    st.error("No institutions found in `call_reports.db`.")
    st.stop()

col_s1, col_s2 = st.columns([3.2, 1.0], vertical_alignment="bottom")
with col_s2:
    filter_type = st.selectbox(
        "Filter Search List",
        ["All (BHCs & Banks)", "Holding Companies Only", "Bank Subsidiaries Only"],
        index=0,
        key="dossier_list_filter",
    )

if filter_type == "Holding Companies Only":
    visible_labels = [k for k in all_labels if k.startswith("🏢")]
elif filter_type == "Bank Subsidiaries Only":
    visible_labels = [k for k in all_labels if k.startswith("🏦")]
else:
    visible_labels = all_labels

if not visible_labels:
    visible_labels = all_labels

default_idx = 0
saved_entity = st.session_state.get("dossier_selected_entity")
if saved_entity in visible_labels:
    default_idx = visible_labels.index(saved_entity)

with col_s1:
    chosen_entity = st.selectbox(
        "Search Institution (Type BHC Name, Ticker, Bank Name, or FDIC Cert #)",
        visible_labels,
        index=default_idx,
        key="dossier_unified_select",
    )
st.session_state["dossier_selected_entity"] = chosen_entity

entity_type, selected_parent_rssd, selected_bank_rssd = entity_lookup[chosen_entity]

# Resolve full corporate family
if selected_parent_rssd:
    family_banks = banks_list[banks_list["parent_rssd_id"] == selected_parent_rssd].copy()
    is_multibank = len(family_banks) > 1
    bhc_rec = bhc_records.get(selected_parent_rssd, {})
    bhc_name = str(bhc_rec.get("bhc_name") or f"Parent BHC (RSSD #{selected_parent_rssd})")
    if selected_bank_rssd is None and not family_banks.empty:
        selected_bank_rssd = int(family_banks.iloc[0]["rssd_id"])
else:
    family_banks = banks_list[banks_list["rssd_id"] == selected_bank_rssd].copy()
    is_multibank = False
    bhc_rec = {}
    bhc_name = None

# Corporate Structure Status Banner
if selected_parent_rssd:
    if len(family_banks) == 0:
        struct_badge = "Holding Company (No Active FDIC Bank Subsidiary in `banks`)"
    elif is_multibank:
        struct_badge = f"Multi-Bank Holding Company ({len(family_banks)} FDIC Subsidiaries)"
    else:
        struct_badge = "Single-Bank Holding Company (1 FDIC Subsidiary)"

    meta_bits = [f"**Parent BHC:** {bhc_name} (RSSD #{selected_parent_rssd})"]
    if bhc_rec.get("ticker"):
        meta_bits.append(f"**Ticker:** `{bhc_rec['ticker']}`")
    if pd.notna(bhc_rec.get("sec_cik")):
        meta_bits.append(f"**SEC CIK:** `{bhc_rec['sec_cik']}`")
    if pd.notna(bhc_rec.get("lei")):
        meta_bits.append(f"**LEI:** `{bhc_rec['lei']}`")
    meta_bits.append(f"**Structure:** {struct_badge}")
    st.info(" &nbsp;|&nbsp; ".join(meta_bits))
else:
    st.info(
        "**Independent Depository Institution** — No Top-Tier Bank Holding Company. "
        "All capital, liquidity, and earnings reside at the bank charter level."
    )

show_notes = st.toggle(
    "Show 'What This Unlocks' Chart Insights", value=True, key="t2_show_notes"
)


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


# ==========================================
# TOP-LEVEL DOSSIER TABS (ADAPTIVE TO STRUCTURE)
# ==========================================
if selected_parent_rssd:
    tab_bhc, tab_bridge, tab_bank = st.tabs([
        "🏢 1. Parent Holding Company (FR Y-9C / Y-9LP)",
        "🔗 2. Parent-to-Subsidiary Bridge",
        f"🏦 3. Bank Subsidiary 12Q ({len(family_banks)} Charter{'s' if len(family_banks) != 1 else ''})",
    ])
else:
    (tab_bank,) = st.tabs(["🏦 Bank 12-Quarter CAMELS Trajectory"])
    tab_bhc = None
    tab_bridge = None

# ==========================================
# TAB A: PARENT HOLDING COMPANY (FR Y-9C & Y-9LP)
# ==========================================
if tab_bhc is not None:
    with tab_bhc:
        st.markdown(
            f"### {ICON_BANK}Consolidated &amp; Parent-Only Holding Company Profile",
            unsafe_allow_html=True,
        )

        bhc_hist = (
            run_query(
                f"""
                SELECT report_date,
                       total_assets / 1000.0 AS assets_m,
                       total_liabilities / 1000.0 AS liabilities_m,
                       total_equity / 1000.0 AS equity_m,
                       total_deposits / 1000.0 AS deposits_m,
                       total_loans / 1000.0 AS loans_m,
                       cet1_ratio * 100 AS cet1_pct,
                       tier1_leverage_ratio * 100 AS leverage_pct,
                       texas_ratio * 100 AS texas_pct,
                       npa_to_assets * 100 AS npa_pct,
                       cre_to_tier1_plus_acl * 100 AS cre_pct,
                       unrealized_gl_to_cet1 * 100 AS unrl_gl_cet1_pct,
                       roa * 100 AS roa_pct,
                       bank_z_score,
                       {safe_col_sql(bhc_cols, "double_leverage_ratio", "double_leverage_ratio * 100")} AS double_lev_pct,
                       {safe_col_sql(bhc_cols, "parent_debt_to_equity", "parent_debt_to_equity * 100")} AS parent_dte_pct,
                       {safe_col_sql(bhc_cols, "parent_cash_runway_yrs", "parent_cash_runway_yrs")} AS cash_runway_yrs,
                       {safe_col_sql(bhc_cols, "sub_dividend_reliance", "sub_dividend_reliance * 100")} AS div_reliance_pct,
                       {safe_col_sql(bhc_cols, "bhc_adj_tce_ratio", "bhc_adj_tce_ratio * 100")} AS bhc_adj_tce_pct,
                       {safe_col_sql(bhc_cols, "parent_cash", "parent_cash / 1000.0")} AS parent_cash_m
                FROM bhc_quarterly_metrics
                WHERE parent_rssd_id = ?
                ORDER BY report_date ASC
                """,
                (selected_parent_rssd,),
            )
            if has_bhc_metrics
            else pd.DataFrame()
        )

        if bhc_hist.empty:
            st.info(
                f"No FR Y-9C / FR Y-9LP filings found in `bhc_quarterly_metrics` for **{bhc_name}**. "
                "(Note: Only holding companies with ≥ $3B in consolidated assets file quarterly FR Y-9C / Y-9LP.)"
            )
        else:
            for c in bhc_hist.columns:
                if c != "report_date":
                    bhc_hist[c] = pd.to_numeric(bhc_hist[c], errors="coerce").astype("float64")

            bl = bhc_hist.iloc[-1]
            st.markdown(
                f'<div class="sla-focal-label">Consolidated &amp; Parent-Only Snapshot ({bl["report_date"]})</div>',
                unsafe_allow_html=True,
            )
            b1, b2, b3, b4, b5, b6 = st.columns(6)
            b1.metric("Consolidated Assets", f"${bl['assets_m'] / 1000:,.2f} B")
            b2.metric("Consolidated CET1", fmt_pct(bl["cet1_pct"], 2))
            b3.metric("Tier 1 Leverage", fmt_pct(bl["leverage_pct"], 2))

            dl_lbl, dl_col = metric_status(
                bl["double_lev_pct"],
                lambda x: x > DOUBLE_LEVERAGE_WATCH,
                lambda x: x > DOUBLE_LEVERAGE_SEVERE,
            )
            b4.metric("Double Leverage (Y-9LP)", fmt_pct(bl["double_lev_pct"], 1), dl_lbl, delta_color=dl_col)

            rw_val = bl["cash_runway_yrs"]
            rw_disp = f"{rw_val:.1f} yrs" if pd.notna(rw_val) else "N/A"
            rw_lbl, rw_col = metric_status(
                rw_val,
                lambda x: x < PARENT_CASH_RUNWAY_WATCH,
                lambda x: x < PARENT_CASH_RUNWAY_SEVERE,
            )
            b5.metric("Parent Cash Runway", rw_disp, rw_lbl, delta_color=rw_col)
            b6.metric("Sub Dividend Reliance", fmt_pct(bl["div_reliance_pct"], 1))

            bc1, bc2 = st.columns(2)
            with bc1:
                plot_multi_box(
                    bhc_hist,
                    {
                        "double_lev_pct": "Double Leverage Ratio (%)",
                        "parent_dte_pct": "Parent Debt / Equity (%)",
                    },
                    "Parent-Only Leverage & Double Leverage (FR Y-9LP, %)",
                    "Ratio (%)",
                    refs=[
                        (DOUBLE_LEVERAGE_WATCH, "120% Fed Watch", "dash", SLATE_BLUE),
                        (DOUBLE_LEVERAGE_SEVERE, "135% Severe", "dot", "#B91C1C"),
                    ],
                    note="Double Leverage > 120% indicates parent-level debt is funding subsidiary equity—creating fixed debt-service obligations dependent on bank dividends.",
                    show_notes=show_notes,
                )
            with bc2:
                plot_multi_box(
                    bhc_hist,
                    {
                        "cet1_pct": "Consolidated CET1 (%)",
                        "leverage_pct": "Consolidated Tier 1 Lev (%)",
                        "bhc_adj_tce_pct": "Consolidated Adj. TCE (%)",
                    },
                    "Consolidated BHC Capital & Mark-to-Market TCE (FR Y-9C, %)",
                    "Ratio (%)",
                    refs=[
                        (BASEL_CET1_BUFFER, "7% CET1 Buffer", "dash", CHARCOAL),
                        (PCA_T1_LEV_WELL_CAP, "5% Well-Cap Lev", "dot", SLATE_BLUE),
                    ],
                    note="Compares regulatory capital against mark-to-market Adjusted TCE across the consolidated enterprise.",
                    show_notes=show_notes,
                )

            bc3, bc4 = st.columns(2)
            with bc3:
                plot_box(
                    bhc_hist,
                    "cash_runway_yrs",
                    "Parent-Only Cash Runway (Years of Operating + Interest Expense)",
                    "Years",
                    PASTEL_PRIMARY_PALETTE[3],
                    [(PARENT_CASH_RUNWAY_WATCH, "1.0 Yr Minimum Cushion", "dash", CHARCOAL)],
                    note="Tests Federal Reserve 'Source of Strength' capacity—how long the parent can service debt without upstream bank dividends.",
                    show_notes=show_notes,
                )
            with bc4:
                plot_multi_box(
                    bhc_hist,
                    {
                        "texas_pct": "Consolidated Texas Ratio (%)",
                        "unrl_gl_cet1_pct": "Consolidated Unrl G/L / CET1 (%)",
                    },
                    "Consolidated BHC Credit & Securities Overhang (%)",
                    "Percentage (%)",
                    refs=[
                        (TEXAS_RATIO_WATCH, "50% Texas Watch", "dash", SLATE_BLUE),
                        (UNRL_GL_CET1_WATCH, "-25% AOCI Watch", "dot", "#B91C1C"),
                    ],
                    note="Tracks consolidated problem-asset pressure alongside unrealized bond losses.",
                    show_notes=show_notes,
                )

        # Child Bank Subsidiaries Roster
        st.markdown(
            f"### {ICON_LAYERS}FDIC-Insured Bank Subsidiaries Roster ({len(family_banks)})",
            unsafe_allow_html=True,
        )
        if family_banks.empty:
            st.info(f"No FDIC-insured bank subsidiaries linked to **{bhc_name}** in `banks`.")
        else:
            rssd_placeholders = ",".join(["?"] * len(family_banks))
            scor_c = safe_col_sql(avail_cols, "scor_proxy_score", "ROUND(m.scor_proxy_score, 1)")
            roster_df = run_query(
                f"""
                SELECT b.cert_number AS "FDIC Cert",
                       b.bank_name AS "Bank Subsidiary",
                       b.state AS "State",
                       m.report_date AS "Quarter",
                       ROUND(m.total_assets / 1000.0, 1) AS "Assets ($M)",
                       ROUND(m.total_deposits / 1000.0, 1) AS "Deposits ($M)",
                       ROUND(m.tier1_leverage_ratio * 100, 2) AS "Tier 1 Lev (%)",
                       ROUND(m.texas_ratio * 100, 1) AS "Texas Ratio (%)",
                       ROUND(m.cre_to_tier1_plus_acl * 100, 0) AS "CRE / Cap (%)",
                       {scor_c} AS "SCOR Proxy"
                FROM quarterly_metrics m
                JOIN banks b ON m.rssd_id = b.rssd_id
                WHERE m.rssd_id IN ({rssd_placeholders})
                  AND m.report_date = (SELECT MAX(report_date) FROM quarterly_metrics)
                ORDER BY m.total_assets DESC
                """,
                tuple(int(x) for x in family_banks["rssd_id"].tolist()),
            )
            if roster_df.empty:
                st.info("No latest-quarter Call Report metrics found for linked bank subsidiaries.")
            else:
                st.dataframe(
                    roster_df.style.format(
                        {
                            "FDIC Cert": "{:.0f}",
                            "Assets ($M)": "{:,.1f}",
                            "Deposits ($M)": "{:,.1f}",
                            "Tier 1 Lev (%)": "{:.2f}",
                            "Texas Ratio (%)": "{:.1f}",
                            "CRE / Cap (%)": "{:.0f}",
                            "SCOR Proxy": "{:.1f}",
                        },
                        na_rep="—",
                    ),
                    use_container_width=True,
                    hide_index=True,
                )

# ==========================================
# TAB B: PARENT-TO-SUBSIDIARY BRIDGE
# ==========================================
if tab_bridge is not None:
    with tab_bridge:
        st.markdown(
            f"### {ICON_LAYERS}Consolidated BHC vs. Sum of Bank Subsidiaries (Non-Bank Delta)",
            unsafe_allow_html=True,
        )
        st.caption(
            "Compares the latest Consolidated FR Y-9C balance sheet against the aggregate of all "
            "FDIC-insured child bank Call Reports. Positive deltas reveal non-bank subsidiaries "
            "(broker-dealers, private credit, mortgage, fintech) and parent-company assets/debt."
        )

        if not has_bhc_metrics:
            st.info("No `bhc_quarterly_metrics` table found. Run `2_build_database.py` first.")
        else:
            bhc_latest = run_query(
                "SELECT report_date, total_assets, total_liabilities, total_equity, "
                "total_deposits, total_loans FROM bhc_quarterly_metrics "
                "WHERE parent_rssd_id = ? ORDER BY report_date DESC LIMIT 1",
                (selected_parent_rssd,),
            )
            if bhc_latest.empty or family_banks.empty:
                st.info(
                    f"Both FR Y-9C data and at least one linked FDIC bank subsidiary are required "
                    f"to construct the bridge for **{bhc_name}**."
                )
            else:
                b_q = bhc_latest.iloc[0]["report_date"]
                rssd_placeholders = ",".join(["?"] * len(family_banks))
                subs_sum = run_query(
                    f"""
                    SELECT SUM(total_assets) AS total_assets,
                           SUM(total_liabilities) AS total_liabilities,
                           SUM(total_equity) AS total_equity,
                           SUM(total_deposits) AS total_deposits,
                           SUM(total_loans) AS total_loans
                    FROM quarterly_metrics
                    WHERE rssd_id IN ({rssd_placeholders})
                      AND report_date = ?
                    """,
                    tuple(int(x) for x in family_banks["rssd_id"].tolist()) + (b_q,),
                )
                if subs_sum.empty or pd.isna(subs_sum.iloc[0]["total_assets"]):
                    st.info(f"No matching Call Report quarter ({b_q}) found for child banks.")
                else:
                    br_rows = []
                    for label, col in [
                        ("Total Assets ($M)", "total_assets"),
                        ("Total Loans ($M)", "total_loans"),
                        ("Total Deposits ($M)", "total_deposits"),
                        ("Total Liabilities ($M)", "total_liabilities"),
                        ("Total Equity ($M)", "total_equity"),
                    ]:
                        bhc_v = float(bhc_latest.iloc[0][col] or 0) / 1000.0
                        sub_v = float(subs_sum.iloc[0][col] or 0) / 1000.0
                        delta = bhc_v - sub_v
                        pct = (delta / bhc_v * 100.0) if bhc_v else 0.0
                        br_rows.append({
                            "Balance Sheet Line": label,
                            f"Consolidated BHC ({b_q})": bhc_v,
                            f"Sum of {len(family_banks)} Bank Sub(s)": sub_v,
                            "Implied Non-Bank / Parent Delta ($M)": delta,
                            "Non-Bank Share (%)": pct,
                        })
                    bridge_df = pd.DataFrame(br_rows)
                    st.dataframe(
                        bridge_df.style.format(
                            {
                                f"Consolidated BHC ({b_q})": "{:,.1f}",
                                f"Sum of {len(family_banks)} Bank Sub(s)": "{:,.1f}",
                                "Implied Non-Bank / Parent Delta ($M)": "{:+,.1f}",
                                "Non-Bank Share (%)": "{:+.1f}%",
                            }
                        ),
                        use_container_width=True,
                        hide_index=True,
                    )

# ==========================================
# TAB C: BANK SUBSIDIARY 12Q CAMELS TRAJECTORY
# ==========================================
with tab_bank:
    if family_banks.empty:
        st.info(
            f"No active FDIC-insured bank subsidiaries found in `banks` for **{bhc_name or 'this institution'}**."
        )
        st.stop()

    if is_multibank:
        sub_labels = family_banks["label"].tolist()
        sub_idx = 0
        if selected_bank_rssd in family_banks["rssd_id"].values:
            sub_idx = family_banks["rssd_id"].tolist().index(selected_bank_rssd)
        chosen_sub_label = st.selectbox(
            "Inspecting Bank Subsidiary (Multi-Bank Holding Company)",
            sub_labels,
            index=sub_idx,
            key="dossier_sub_picker",
        )
        bank_meta = family_banks.loc[family_banks["label"] == chosen_sub_label].iloc[0]
    else:
        bank_meta = family_banks.iloc[0]

    active_rssd = int(bank_meta["rssd_id"])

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
        (active_rssd,),
    )

    if hist.empty:
        st.info("No historical Call Report records found for this bank.")
        st.stop()

    for col in hist.columns:
        if col != "report_date":
            hist[col] = pd.to_numeric(hist[col], errors="coerce").astype("float64")

    sub_ov, sub_c, sub_a, sub_e, sub_l, sub_s = st.tabs([
        "1. Overview & 5-Gate Scorecard",
        "2. C — Capital Adequacy",
        "3. A — Asset Quality & CRE",
        "4. E — Earnings & Efficiency",
        "5. L — Liquidity & Funding",
        "6. S — Sensitivity to Market Risk",
    ])

    with sub_ov:
        latest = hist.iloc[-1]
        cert_disp = int(float(bank_meta["cert_number"])) if pd.notna(bank_meta["cert_number"]) else "N/A"
        st.markdown(
            f"**Bank Subsidiary:** {bank_meta['bank_name']} &nbsp;|&nbsp; **FDIC Cert:** #{cert_disp}"
            f" &nbsp;|&nbsp; **RSSD ID:** {active_rssd} &nbsp;|&nbsp; **State:** {bank_meta['state'] or 'N/A'}"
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

        k1, k2, k3, k4, k5, k6 = st.columns(6)
        k1.metric("Total Assets", f"${latest['assets_m']:,.1f} M")
        k2.metric("Total Liabilities", f"${latest['liabilities_m']:,.1f} M")
        k3.metric("Total Equity", f"${latest['equity_m']:,.1f} M")
        k4.metric("Total Deposits", f"${latest['deposits_m']:,.1f} M")
        k5.metric("Annualized ROA", fmt_pct(latest["roa_pct"], 2))
        k6.metric("SCOR Proxy (0–100)", scor_disp, scor_lbl, delta_color=scor_col)

        c1, c2 = st.columns(2)
        with c1:
            plot_multi_box(
                hist,
                {
                    "texas_pct": "Texas Ratio (%)",
                    "leverage_pct": "Tier 1 Leverage (%)",
                    "npa_pct": "Noncurrent / Assets (%)",
                    "unrl_gl_cet1_pct": "Unrl G/L / CET1 (%)",
                    "uninsured_pct": "Uninsured Dep (%)",
                },
                "Core Troubled-Bank & Funding Trajectory (%)",
                "Percentage (%)",
                refs=[(0.0, "", "dot", BORDER_GREY)],
                note=CHART_NOTES["overview_5gate"],
                show_notes=show_notes,
            )
        with c2:
            plot_multi_box(
                hist,
                {
                    "assets_m": "Total Assets ($M)",
                    "liabilities_m": "Total Liabilities ($M)",
                    "deposits_m": "Total Deposits ($M)",
                    "equity_m": "Total Equity ($M)",
                },
                "Balance Sheet Trajectory ($ Millions)",
                "$ Millions",
                note=CHART_NOTES["overview_bs"],
                show_notes=show_notes,
            )

    with sub_c:
        plot_multi_box(
            hist,
            {
                "total_rbc_pct": "Total Risk-Based Capital (%)",
                "cet1_pct": "Reported CET1 (%)",
                "adj_cet1_pct": "Adjusted CET1 (incl. Unrl G/L, %)",
                "leverage_pct": "Tier 1 Leverage (%)",
            },
            "Regulatory Capital Stack (%)", "Ratio (%)",
            refs=[
                (BASEL_TOTAL_RBC_WELL_CAP, "10% Well-Cap Total RBC", "dot", SLATE_BLUE),
                (BASEL_CET1_BUFFER, "7% CET1 + Buffer", "dash", CHARCOAL),
                (PCA_T1_LEV_UNDERCAP, "4% PCA Leverage Floor", "dash", "#B91C1C"),
            ],
            note=CHART_NOTES["cap_stack"], show_notes=show_notes,
        )
        r2c1, r2c2 = st.columns(2)
        with r2c1:
            plot_box(hist, "scor_proxy", "FDIC SCOR Proxy — 12-Factor Downgrade Risk Index (0–100)", "SCOR Proxy", PASTEL_PRIMARY_PALETTE[1], [(SCOR_PROXY_WATCH, "50.0 Watch", "dash", SLATE_BLUE), (SCOR_PROXY_SEVERE, "75.0 High Risk", "dot", "#B91C1C")], note=CHART_NOTES["scor_proxy"], show_notes=show_notes)
        with r2c2:
            plot_box(hist, "composite_camels_z", "Composite CAMELS Z-Score (Peer Multi-Factor)", "Composite Z", PASTEL_PRIMARY_PALETTE[0], [(CAMELS_Z_WATCH, "+1.50 Outlier", "dash", SLATE_BLUE), (CAMELS_Z_SEVERE, "+2.00 Acute", "dot", CHARCOAL)], note=CHART_NOTES["camels_z"], show_notes=show_notes)
        r3c1, r3c2 = st.columns(2)
        with r3c1:
            plot_box(hist, "bank_z_score", "Bank Z-Score (Distance to Default)", "Bank Z-Score", PASTEL_PRIMARY_PALETTE[3], [(BANK_Z_THIN_CUSHION, "< 10.0 Thin", "dash", CHARCOAL)], note=CHART_NOTES["bank_z"], show_notes=show_notes)
        with r3c2:
            plot_box(hist, "altman_z_prime", "Modified Altman Z''-Score", "Altman Z''", PASTEL_PRIMARY_PALETTE[2], [(ALTMAN_Z_SAFE, "2.60 Safe", "dash", SLATE_BLUE), (ALTMAN_Z_DISTRESS, "1.10 Distress", "dot", CHARCOAL)], note=CHART_NOTES["altman_z"], show_notes=show_notes)

    with sub_a:
        a1, a2 = st.columns(2)
        with a1:
            plot_multi_box(hist, {"cre_pct": "Total CRE / (Tier 1 + ACL) (%)", "cd_pct": "C&D / (Tier 1 + ACL) (%)"}, "CRE & Construction Concentration (% of Tier 1 + ACL)", "% of Tier 1 + ACL", refs=[(CRE_CAP_GUIDANCE, "300% CRE", "dash", "#B91C1C"), (CD_CAP_GUIDANCE, "100% C&D", "dot", CHARCOAL)], note=CHART_NOTES["cre_cd"], show_notes=show_notes)
        with a2:
            plot_multi_box(hist, {"npa_pct": "Noncurrent Assets / Total Assets (%)", "nco_pct": "Annualized Net Charge-Offs (%)"}, "Problem Assets vs. Realized Charge-Offs (%)", "Rate (%)", refs=[(NPA_TO_ASSETS_WATCH, "2.0% NPA", "dash", CHARCOAL), (NCO_RATE_ELEVATED, "1.0% NCO", "dot", "#B91C1C")], note=CHART_NOTES["npa_nco"], show_notes=show_notes)
        cr1, cr2 = st.columns(2)
        with cr1:
            plot_box(hist, "texas_pct", "Texas Ratio (%) — Tangible Equity + ACL", "Texas Ratio (%)", PASTEL_PRIMARY_PALETTE[1], [(TEXAS_RATIO_WATCH, "50% Watch", "dash", SLATE_BLUE), (TEXAS_RATIO_SEVERE, "100% Severe", "dot", CHARCOAL)], note=CHART_NOTES["texas_ratio"], show_notes=show_notes)
        with cr2:
            plot_box(hist, "acl_cov_pct", "Allowance for Credit Losses (ACL) / NPLs (%)", "ACL / NPL (%)", PASTEL_PRIMARY_PALETTE[4], [(ACL_NPL_FULL_COVERAGE, "100% Full", "dash", SLATE_BLUE)], note=CHART_NOTES["acl_npl"], show_notes=show_notes)
        cr3, cr4 = st.columns(2)
        with cr3:
            plot_box(hist, "cre_3yr_growth_pct", "3-Year (12Q) CRE Loan Growth (%)", "3Y CRE Growth (%)", PASTEL_PRIMARY_PALETTE[0], [(CRE_3YR_GROWTH_GUIDANCE, "50% Rapid", "dash", CHARCOAL)], note=CHART_NOTES["cre_growth_3y"], show_notes=show_notes)
        with cr4:
            plot_box(hist, "z_hist_npl", "12-Quarter Rolling NPL Z-Score", "Rolling Z (SD)", PASTEL_PRIMARY_PALETTE[1], [(ROLLING_NPL_Z_BREAK, "+2.00 SD", "dash", CHARCOAL)], note=CHART_NOTES["npl_z"], show_notes=show_notes)
        cr5, cr6 = st.columns(2)
        with cr5:
            plot_multi_box(hist, {"ndfi_m": "Funded NDFI Loans ($M)", "ndfi_unused_m": "Unused NDFI Commitments ($M)"}, "NDFI Funded Loans vs. Unused Commitments ($ Millions)", "$ Millions", note=CHART_NOTES["ndfi_vol"], show_notes=show_notes)
        with cr6:
            plot_box(hist, "ndfi_cap_pct", "NDFI Loans / (Tier 1 Capital + ACL) (%)", "NDFI / Cap (%)", PASTEL_PRIMARY_PALETTE[1], [(NDFI_CAP_CONCENTRATION, "100% Cap", "dash", CHARCOAL)], note=CHART_NOTES["ndfi_cap"], show_notes=show_notes)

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

    with sub_e:
        e1, e2 = st.columns(2)
        with e1:
            plot_multi_box(hist, {"ppnr_pct": "PPNR / Assets (%)", "roa_pct": "Annualized ROA (%)"}, "Core Earnings Waterfall: PPNR vs. ROA (% of Assets)", "% of Assets", refs=[(PPNR_STRONG, "1.5% PPNR", "dot", SLATE_BLUE), (ROA_STRONG, "1.0% ROA", "dash", CHARCOAL), (ROA_BREAKEVEN, "0%", "dot", "#B91C1C")], note=CHART_NOTES["ppnr_roa"], show_notes=show_notes)
        with e2:
            plot_multi_box(hist, {"nim_pct": "Annualized NIM (%)", "cod_pct": "Cost of Deposits (%)"}, "Spread vs. Funding Cost: NIM & Cost of Deposits (%)", "Rate (%)", note=CHART_NOTES["nim_cod"], show_notes=show_notes)
        e3, e4 = st.columns(2)
        with e3:
            plot_box(hist, "rotce_pct", "Return on Tangible Common Equity — ROTCE (%)", "ROTCE (%)", PASTEL_PRIMARY_PALETTE[3], [(ROTCE_STRONG, "12% Strong", "dash", SLATE_BLUE), (ROTCE_HURDLE, "8% Hurdle", "dot", CHARCOAL)], note=CHART_NOTES["rotce"], show_notes=show_notes)
        with e4:
            plot_box(hist, "efficiency_pct", "Efficiency Ratio (%)", "Efficiency (%)", PASTEL_PRIMARY_PALETTE[2], [(EFFICIENCY_STRONG, "65% Strong", "dash", SLATE_BLUE), (EFFICIENCY_WEAK, "80% Weak", "dot", "#B91C1C")], note=CHART_NOTES["efficiency"], show_notes=show_notes)
        e5, e6 = st.columns(2)
        with e5:
            plot_box(hist, "fee_inc_pct", "Fee Income Mix (%)", "Fee Income (%)", PASTEL_PRIMARY_PALETTE[4], note=CHART_NOTES["fee_inc"], show_notes=show_notes)
        with e6:
            plot_box(hist, "op_lev_pct", "Operating Leverage YoY (%)", "Op. Leverage (%)", PASTEL_PRIMARY_PALETTE[2], [(0.0, "0% Positive", "dash", CHARCOAL)], note=CHART_NOTES["op_lev"], show_notes=show_notes)

    with sub_l:
        l1, l2 = st.columns(2)
        with l1:
            plot_multi_box(hist, {"uninsured_pct": "Uninsured Deposits (%)", "nib_pct": "NIB Deposits (%)", "brokered_pct": "Brokered Deposits (%)"}, "Deposit Franchise & Stability (% of Total Deposits)", "% of Deposits", refs=[(UNINSURED_DEP_SEVERE, "50% Uninsured", "dash", "#B91C1C"), (NIB_CORE_BENCHMARK, "20% NIB Core", "dot", SLATE_BLUE)], note=CHART_NOTES["dep_franchise"], show_notes=show_notes)
        with l2:
            plot_multi_box(hist, {"liquid_ratio_pct": "Liquid Assets / Assets (%)", "fhlb_assets_pct": "FHLB Advances / Assets (%)"}, "Liquidity Cushion vs. FHLB Borrowing (% of Assets)", "% of Assets", refs=[(FHLB_ASSETS_WATCH, "15% FHLB", "dash", "#B91C1C"), (LIQUID_ASSETS_THIN, "12% Thin Liq", "dot", CHARCOAL)], note=CHART_NOTES["liq_fhlb"], show_notes=show_notes)
        l3, l4 = st.columns(2)
        with l3:
            plot_multi_box(hist, {"uninsured_m": "Uninsured Deposits ($M)", "liquid_m": "Liquid Assets ($M)"}, "Uninsured Deposits vs. Liquid Assets ($ Millions)", "$ Millions", note=CHART_NOTES["unins_vs_liq"], show_notes=show_notes)
        with l4:
            plot_box(hist, "ltd_pct", "Loans-to-Deposits Ratio (%)", "Loans / Deposits (%)", PASTEL_PRIMARY_PALETTE[2], [(LTD_STRETCH, "90% Stretch", "dash", SLATE_BLUE), (LTD_LOANED_UP, "100% Loaned-Up", "dot", CHARCOAL)], note=CHART_NOTES["ltd"], show_notes=show_notes)
        l5, l6 = st.columns(2)
        with l5:
            plot_box(hist, "z_hist_uninsured_qoq", "12Q Rolling Uninsured Deposit Growth Z-Score", "Rolling Z (SD)", PASTEL_PRIMARY_PALETTE[0], [(ROLLING_UNINSURED_Z_SPIKE, "+2.0 SD", "dash", SLATE_BLUE), (ROLLING_UNINSURED_Z_RUN, "-2.0 SD", "dot", CHARCOAL)], note=CHART_NOTES["unins_z"], show_notes=show_notes)
        with l6:
            plot_multi_box(hist, {"repos_m": "Repos / Liabilities ($M)", "rev_repos_m": "Reverse Repos / Assets ($M)"}, "Repurchase & Reverse Repurchase Agreements ($ Millions)", "$ Millions", note=CHART_NOTES["repos"], show_notes=show_notes)

    with sub_s:
        s1, s2 = st.columns(2)
        with s1:
            plot_multi_box(hist, {"afs_gl_m": "AFS Unrealized G/L ($M)", "htm_gl_m": "HTM Unrealized G/L ($M)"}, "Unrealized AFS & HTM Securities Gain/Loss ($ Millions)", "Unrealized G/L ($M)", refs=[(0.0, "Zero Line", "dash", CHARCOAL)], note=CHART_NOTES["unrl_dollars"], show_notes=show_notes)
        with s2:
            plot_box(hist, "unrl_gl_cet1_pct", "Combined AFS + HTM Unrealized G/L (% of CET1 Capital)", "% of CET1 Capital", PASTEL_PRIMARY_PALETTE[4], [(UNRL_GL_CET1_WATCH, "-25% Watch", "dash", SLATE_BLUE), (UNRL_GL_CET1_SEVERE, "-50% Severe", "dot", CHARCOAL), (UNRL_GL_CET1_FULL_EROSION, "-100% Full", "dot", "#B91C1C")], note=CHART_NOTES["unrl_cet1"], show_notes=show_notes)
        plot_multi_box(hist, {"res_1_4_pct": "1–4 Family Residential Mortgages (% Assets)", "rmbs_pct": "RMBS (% Assets)"}, "Long-Duration Residential Exposure (% of Total Assets)", "% of Assets", refs=[(RES_DURATION_WATCH, "25% Watch", "dash", CHARCOAL)], note=CHART_NOTES["res_duration"], show_notes=show_notes)
