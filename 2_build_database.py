import glob
import os
import sqlite3
import json
import time
import numpy as np
import pandas as pd
import requests

from pathlib import Path
BHC_DIR = Path("raw_data") / "bhc_data"

DB_PATH = "call_reports.db"

# ============================================================
# PART 1: FFIEC CALL REPORT LOADER & TROUBLED-BANK / BROKERED METRICS
# ============================================================
def load_schedule(quarter_dir, schedule_keyword):
    """Loads and merges ALL split parts (e.g., 1 of 2, 2 of 2) of an FFIEC schedule."""
    pattern = os.path.join(quarter_dir, f"*{schedule_keyword}*.txt")
    files = sorted(glob.glob(pattern))
    if not files:
        return pd.DataFrame()

    merged = None
    for f in files:
        part = pd.read_csv(f, sep="\t", skiprows=[1], low_memory=False)
        part.columns = [str(c).strip() for c in part.columns]
        part = part.loc[:, ~part.columns.duplicated()]
        if merged is None:
            merged = part
        elif "IDRSSD" in part.columns:
            new_cols = [c for c in part.columns if c not in merged.columns]
            if new_cols:
                merged = merged.merge(part[["IDRSSD"] + new_cols], on="IDRSSD", how="left")
    return merged


def get_col(frame, rcfd_code, rcon_code, default_zero=True):
    """Safely extracts numeric MDRM column, coalescing RCFD (consolidated) and RCON (domestic)."""
    def extract_series(code):
        if not code or code not in frame.columns:
            return pd.Series(np.nan, index=frame.index)
        col = frame[code]
        if isinstance(col, pd.DataFrame):
            col = col.iloc[:, 0]
        return pd.to_numeric(col, errors="coerce")

    s1 = extract_series(rcfd_code)
    s2 = extract_series(rcon_code)
    combined = s1.fillna(s2)
    return combined.fillna(0.0) if default_zero else combined


def build_call_report_data():
    all_quarters = []
    quarter_folders = sorted(glob.glob("raw_data/20*"))
    if not quarter_folders:
        print("Warning: No raw_data/20* folders found. Run 1_download_data.py first.")
        return pd.DataFrame()

    for q_folder in quarter_folders:
        q_date = os.path.basename(q_folder)
        if len(q_date) != 8 or not q_date.isdigit():
            continue
        report_date = f"{q_date[:4]}-{q_date[4:6]}-{q_date[6:]}"
        print(f"Processing Call Report quarter: {report_date}...")

        por = load_schedule(q_folder, "Bulk POR")
        rc = load_schedule(q_folder, "Schedule RC ")
        rca = load_schedule(q_folder, "Schedule RCA")
        rcb = load_schedule(q_folder, "Schedule RCB")
        rcc = load_schedule(q_folder, "Schedule RCC")
        rce = load_schedule(q_folder, "Schedule RCE")
        rcl = load_schedule(q_folder, "Schedule RCL")
        rcm = load_schedule(q_folder, "Schedule RCM")
        rcn = load_schedule(q_folder, "Schedule RCN")
        rco = load_schedule(q_folder, "Schedule RCO")
        rcr = load_schedule(q_folder, "Schedule RCR")
        ri = load_schedule(q_folder, "Schedule RI ")

        if por.empty or rc.empty:
            print(f"  Skipping {report_date}: missing POR or Schedule RC.")
            continue

        df = por[[
            "IDRSSD",
            "FDIC Certificate Number",
            "Financial Institution Name",
            "Financial Institution State",
        ]].copy()
        df.columns = ["rssd_id", "cert_number", "bank_name", "state"]
        df["rssd_id"] = pd.to_numeric(df["rssd_id"], errors="coerce")
        df = df.dropna(subset=["rssd_id"]).drop_duplicates(subset=["rssd_id"])
        df["report_date"] = report_date

        # Preserve POR address fields aligned by IDRSSD
        por_addr = por[["IDRSSD"]].copy()
        por_addr["IDRSSD"] = pd.to_numeric(por_addr["IDRSSD"], errors="coerce")
        por_addr["street_address"] = (
            por["Financial Institution Street Address"]
            if "Financial Institution Street Address" in por.columns
            else np.nan
        )
        por_addr["zip_code"] = (
            por["Financial Institution Zip Code"].astype(str).str[:5]
            if "Financial Institution Zip Code" in por.columns
            else np.nan
        )
        por_addr = por_addr.dropna(subset=["IDRSSD"]).drop_duplicates(subset=["IDRSSD"])
        df = df.merge(por_addr, left_on="rssd_id", right_on="IDRSSD", how="left")
        if "IDRSSD" in df.columns:
            df.drop(columns=["IDRSSD"], inplace=True)

        for sched in [rc, rca, rcb, rcc, rce, rcl, rcm, rcn, rco, rcr, ri]:
            if not sched.empty and "IDRSSD" in sched.columns:
                sched_clean = sched.copy()
                sched_clean.columns = [str(c).strip() for c in sched_clean.columns]
                sched_clean = sched_clean.loc[:, ~sched_clean.columns.duplicated()]
                sched_clean["IDRSSD"] = pd.to_numeric(sched_clean["IDRSSD"], errors="coerce")
                sched_clean = sched_clean.dropna(subset=["IDRSSD"]).drop_duplicates(subset=["IDRSSD"])
                cols_to_add = [c for c in sched_clean.columns if c != "IDRSSD" and c not in df.columns]
                if cols_to_add:
                    df = df.merge(
                        sched_clean[["IDRSSD"] + cols_to_add],
                        left_on="rssd_id",
                        right_on="IDRSSD",
                        how="left",
                    )
                    if "IDRSSD" in df.columns:
                        df.drop(columns=["IDRSSD"], inplace=True)

        # Balance Sheet & Capital (RC & RC-R)
        df["total_assets"] = get_col(df, "RCFD2170", "RCON2170")
        df["avg_total_assets"] = get_col(df, "RCFA3368", "RCOA3368", default_zero=False)
        df["total_liabilities"] = get_col(df, "RCFD2948", "RCON2948")
        df["total_equity"] = get_col(df, "RCFD3210", "RCON3210")

        # Intangible Assets (Goodwill + Other Intangibles) for true Tangible Equity
        total_intang = get_col(df, "RCFD2143", "RCON2143", default_zero=False)
        goodwill_plus_other = get_col(df, "RCFD3163", "RCON3163") + get_col(df, "RCFD0426", "RCON0426")
        df["intangible_assets"] = total_intang.fillna(goodwill_plus_other).fillna(0.0)
        df["tangible_equity"] = (df["total_equity"] - df["intangible_assets"]).clip(lower=0.0)

        df["retained_earnings"] = get_col(df, "RCFD3632", "RCON3632")
        df["tier1_capital"] = get_col(df, "RCFA8274", "RCOA8274")
        
        # Fix CET1 (%), Adjusted CET1 (%), and Unrl G/L / CET1 (%) for Advanced Approaches filers
        df["cet1_capital"] = (
            get_col(df, "RCFAP859", "RCFWP859", default_zero=False)
            .fillna(get_col(df, "", "RCOAP859", default_zero=False))
            .fillna(0.0)
        )
        
        df["total_rwa"] = get_col(df, "RCFAA223", "RCOAA223")

        # Reported Tier 1 Leverage Ratio from Schedule RC-R Part I (normalized to decimal)
        rep_lev = get_col(df, "RCFA7204", "RCOA7204", default_zero=False)
        df["reported_t1_leverage"] = np.where(rep_lev > 1.0, rep_lev / 100.0, rep_lev)
        rep_trbc = get_col(df, "RCFA7205", "RCOA7205", default_zero=False)
        df["total_rbc_ratio"] = np.where(rep_trbc > 1.0, rep_trbc / 100.0, rep_trbc)

        # Liquidity, Deposits & Wholesale Funding (RC, RC-E, RC-M, RC-O)
        df["cash_and_due"] = get_col(df, "RCFD0010", "RCON0010") + get_col(df, "RCFD0071", "RCON0071")
        df["total_securities"] = get_col(df, "RCFD1754", "RCON1754") + get_col(df, "RCFD1773", "RCON1773")
        df["total_deposits"] = get_col(df, "", "RCON2200") + get_col(df, "", "RCFN2200")
                
        # Schedule RC Item 13.a.(1) & 13.b.(1): Domestic + Foreign Noninterest-Bearing Deposits
        df["nib_deposits"] = (
            get_col(df, "", "RCON6631") + get_col(df, "", "RCFN6631")
        )
        
        df["brokered_deposits"] = get_col(df, "", "RCON2365")

        # Schedule RC-E Brokered Deposit Maturity Rollover Wall (<= 1 Year) & Reciprocal Deposits
        # RCONHK06: Brokered deposits <= $250k maturing <= 1 yr
        # RCONK220: Brokered deposits > $250k maturing <= 1 yr
        df["brokered_mat_le_1yr"] = get_col(df, "", "RCONHK06") + get_col(df, "", "RCONK220")
        df["total_reciprocal_deposits"] = get_col(df, "", "RCONJH83")
        df["brokered_reciprocal_deposits"] = get_col(df, "", "RCONG803")
        df["time_dep_over_250k"] = get_col(df, "", "RCONJ474")

        # FHLB Advances (Schedule RC-M, Item 5.a maturity buckets) & Repos / Reverse Repos (RC)
        df["fhlb_borrowings"] = (
            get_col(df, "RCFDF055", "RCONF055")
            + get_col(df, "RCFDF056", "RCONF056")
            + get_col(df, "RCFDF057", "RCONF057")
            + get_col(df, "RCFDF058", "RCONF058")
        )
        df["repos"] = get_col(df, "RCFDB995", "RCONB995")
        df["reverse_repos"] = get_col(df, "RCFDB989", "RCONB989")

        # Hybrid Uninsured Deposits (RCON5597 for >=$1B, FDIC RC-O formula for <$1B)
        if "RCON5597" in df.columns:
            col_5597 = df["RCON5597"]
            if isinstance(col_5597, pd.DataFrame):
                col_5597 = col_5597.iloc[:, 0]
            direct_unins = pd.to_numeric(col_5597, errors="coerce")
        else:
            direct_unins = pd.Series(np.nan, index=df.index)

        est_unins = (
            (get_col(df, "", "RCONF051") - get_col(df, "", "RCONF052") * 250.0).clip(lower=0.0)
            + (get_col(df, "", "RCONF047") - get_col(df, "", "RCONF048") * 250.0).clip(lower=0.0)
        )
        df["uninsured_deposits"] = direct_unins.fillna(est_unins)
        df["insured_deposits"] = (df["total_deposits"] - df["uninsured_deposits"]).clip(lower=0.0)

        # Parent Holding Company RSSD ID
        if "RSSD9364" in df.columns:
            col_9364 = (
                df["RSSD9364"].iloc[:, 0]
                if isinstance(df["RSSD9364"], pd.DataFrame)
                else df["RSSD9364"]
            )
            df["parent_rssd_id"] = pd.to_numeric(col_9364, errors="coerce")
        else:
            df["parent_rssd_id"] = np.nan

        # Thematic Portfolio Metrics (Schedule RC-B & RC-C)
        # Fair Value minus Amortized Cost so negative values = Unrealized Losses
        # AFS: Fair Value (1773) - Amortized Cost (1772)
        # HTM: Fair Value (1771) - Amortized Cost (1754)
        df["ndfi_loans"] = get_col(df, "RCFDJ454", "RCONJ454")
        
        # Schedule RC-C Part I, Memo 10 (NDFI by Type, effective Q4 2024)
        df["ndfi_mortgage"] = get_col(df, "RCFDPV05", "RCONPV05", default_zero=False)
        df["ndfi_business"] = get_col(df, "RCFDPV06", "RCONPV06", default_zero=False)
        df["ndfi_pe"]       = get_col(df, "RCFDPV07", "RCONPV07", default_zero=False)
        df["ndfi_consumer"] = get_col(df, "RCFDPV08", "RCONPV08", default_zero=False)
        df["ndfi_other"]    = get_col(df, "RCFDPV09", "RCONPV09", default_zero=False)
        
        # ---- International Payments, Trade Finance & Correspondent Banking ----
        # Pillar 1: Retail Cross-Border Remittances (Schedule RC-M, Item 16 - Annual Q4)
        df["intl_remit_count"] = get_col(df, "", "RCONN523", default_zero=False)
        df["intl_remit_value"] = get_col(df, "", "RCONN524", default_zero=False)

        # Pillar 2: Trade Finance & Guarantees (Schedule RC-L, Items 2, 3, 4)
        df["comm_lc"]        = get_col(df, "RCFD3411", "RCON3411", default_zero=False)
        df["fin_standby_lc"] = get_col(df, "RCFD3819", "RCON3819", default_zero=False)
        df["perf_standby_lc"]= get_col(df, "RCFD3821", "RCON3821", default_zero=False)

        # Pillar 3: Cross-Border Corporate & Sovereign Lending (Schedule RC-C, Pt I)
        df["ci_loans_non_us"] = get_col(df, "RCFD1764", "RCON1764", default_zero=False)
        df["loans_fgn_govt"]  = get_col(df, "RCFD2081", "RCON2081", default_zero=False)

        # Pillar 4: Correspondent Banking (Nostro/Vostro) & Foreign Office Footprint
        df["due_from_fgn_banks"] = get_col(df, "RCFD0070", "RCON0070", default_zero=False)
        df["fgn_office_deposits"] = get_col(df, "", "RCFN2200", default_zero=False)

        # Domestic-office Vostro deposits of foreign banks & foreign governments (Schedule RC-E)
        fgn_bk_tx  = get_col(df, "", "RCON2213", default_zero=False)
        fgn_bk_ntx = get_col(df, "", "RCON2236", default_zero=False)
        df["fgn_bank_deposits"] = (fgn_bk_tx.fillna(0) + fgn_bk_ntx.fillna(0)).where(
            fgn_bk_tx.notna() | fgn_bk_ntx.notna()
        )

        fgn_gv_tx  = get_col(df, "", "RCON2216", default_zero=False)
        fgn_gv_ntx = get_col(df, "", "RCON2377", default_zero=False)
        df["fgn_govt_deposits"] = (fgn_gv_tx.fillna(0) + fgn_gv_ntx.fillna(0)).where(
            fgn_gv_tx.notna() | fgn_gv_ntx.notna()
        )

        # Schedule RC-L, Item 1.e.(3) (Total Unused Commitments to NDFIs, effective Q4 2024)
        df["ndfi_unused_commitments"] = get_col(df, "RCFDPV11", "RCONPV11", default_zero=False)
        
        # Schedule RC-L, Item 1.e.(3)(a)-(e) (Disaggregated Unused NDFI Commitments, >=$10B banks)
        df["ndfi_unused_mortgage"] = get_col(df, "RCFDPV12", "RCONPV12", default_zero=False)
        df["ndfi_unused_business"] = get_col(df, "RCFDPV13", "RCONPV13", default_zero=False)
        df["ndfi_unused_pe"]       = get_col(df, "RCFDPV14", "RCONPV14", default_zero=False)
        df["ndfi_unused_consumer"] = get_col(df, "RCFDPV15", "RCONPV15", default_zero=False)
        df["ndfi_unused_other"]    = get_col(df, "RCFDPV16", "RCONPV16", default_zero=False)
        
        df["afs_unrealized_gl"] = get_col(df, "RCFD1773", "RCON1773") - get_col(
            df, "RCFD1772", "RCON1772"
        )
        df["htm_unrealized_gl"] = get_col(df, "RCFD1771", "RCON1771") - get_col(
            df, "RCFD1754", "RCON1754"
        )
        df["total_unrealized_gl"] = df["afs_unrealized_gl"] + df["htm_unrealized_gl"]

        df["res_1_4_mortgages"] = (
            get_col(df, "RCON1797", "RCON1797")
            + get_col(df, "RCON5367", "RCON5367")
            + get_col(df, "RCON5368", "RCON5368")
        )
        df["rmbs_securities"] = (
            get_col(df, "RCFDG300", "RCONG300")
            + get_col(df, "RCFDG304", "RCONG304")
            + get_col(df, "RCFDG308", "RCONG308")
            + get_col(df, "RCFDG312", "RCONG312")
            + get_col(df, "RCFDG316", "RCONG316")
            + get_col(df, "RCFDG320", "RCONG320")
        )
        df["lt_securities_gt_5y"] = (
            get_col(df, "RCFDA551", "RCONA551") + get_col(df, "RCFDA552", "RCONA552")
        )

        # Credit Quality & CRE (RC-C & RC-N)
        df["total_loans"] = get_col(df, "RCFD2122", "RCON2122")
        df["cre_loans"] = (
            get_col(df, "RCFDF158", "RCONF158")
            + get_col(df, "RCFDF159", "RCONF159")
            + get_col(df, "RCFD1460", "RCON1460")
            + get_col(df, "RCFDF161", "RCONF161")
        )
        df["cd_loans"] = (
            get_col(df, "RCFDF158", "RCONF158") + get_col(df, "RCFDF159", "RCONF159")
        )
        df["past_due_30_89"] = get_col(df, "RCFD1406", "RCON1406")
        df["past_due_90_plus"] = get_col(df, "RCFD1407", "RCON1407")
        df["nonaccrual_loans"] = get_col(df, "RCFD1403", "RCON1403")
        df["oreo"] = get_col(df, "RCFD2150", "RCON2150")
        df["acl_loans"] = get_col(df, "RCFD3123", "RCON3123")

        # Earnings & Cost of Deposits (Schedule RI - YTD figures annualized based on quarter)
        month_num = int(q_date[4:6])
        ann_factor = 12.0 / month_num if month_num in (3, 6, 9, 12) else 1.0
        df["net_income_ann"] = get_col(df, "RIAD4340", "RIAD4340") * ann_factor
        df["pretax_op_inc_ann"] = get_col(df, "RIAD4301", "RIAD4301") * ann_factor
        df["net_interest_inc_ann"] = (
            get_col(df, "RIAD4074", "RIAD4074") * ann_factor
        )
        df["net_charge_offs_ann"] = (
            get_col(df, "RIAD4635", "RIAD4635")
            - get_col(df, "RIAD4605", "RIAD4605")
        ) * ann_factor

        # Total Interest Expense on Deposits (Schedule RI Item 2.a sub-items)
        # Transaction (4508) + Savings/MMDA (0093) + Time <=250k (HK03) + Time >250k (HK04) + Foreign (4172)
        dep_int_ytd = (
            get_col(df, "RIAD4508", "RIAD4508")
            + get_col(df, "RIAD0093", "RIAD0093")
            + get_col(df, "RIADHK03", "RIADHK03")
            + get_col(df, "RIADHK04", "RIADHK04")
            + get_col(df, "RIAD4172", "RIAD4172")
        )
        df["deposit_int_exp_ann"] = dep_int_ytd * ann_factor
        df["noninterest_inc_ann"] = get_col(df, "RIAD4079", "RIAD4079") * ann_factor
        df["noninterest_exp_ann"] = get_col(df, "RIAD4093", "RIAD4093") * ann_factor
        df["provisions_ann"] = get_col(df, "RIAD4230", "RIAD4230") * ann_factor
        df["gross_charge_offs_ann"] = get_col(df, "RIAD4635", "RIAD4635") * ann_factor

        keep_cols = [
            "rssd_id",
            "cert_number",
            "parent_rssd_id",
            "bank_name",
            "street_address",
            "state",
            "zip_code",
            "report_date",
            "total_assets",
            "avg_total_assets",
            "total_liabilities",
            "total_equity",
            "intangible_assets",
            "tangible_equity",
            "retained_earnings",
            "tier1_capital",
            "cet1_capital",
            "total_rwa",
            "reported_t1_leverage",
            "cash_and_due",
            "total_securities",
            "total_deposits",
            "nib_deposits",
            "brokered_deposits",
            "brokered_mat_le_1yr",
            "total_reciprocal_deposits",
            "brokered_reciprocal_deposits",
            "fhlb_borrowings",
            "repos",
            "reverse_repos",
            "uninsured_deposits",
            "insured_deposits",
            "ndfi_loans",
            "ndfi_mortgage", 
            "ndfi_business", 
            "ndfi_pe", 
            "ndfi_consumer", 
            "ndfi_other", 
            "ndfi_unused_commitments",
            "ndfi_unused_mortgage",
            "ndfi_unused_business",
            "ndfi_unused_pe",
            "ndfi_unused_consumer",
            "ndfi_unused_other",
            "intl_remit_count",
            "intl_remit_value",
            "comm_lc",
            "fin_standby_lc",
            "perf_standby_lc",
            "ci_loans_non_us",
            "loans_fgn_govt",
            "due_from_fgn_banks",
            "fgn_office_deposits",
            "fgn_bank_deposits",
            "fgn_govt_deposits",
            "afs_unrealized_gl",
            "htm_unrealized_gl",
            "total_unrealized_gl",
            "res_1_4_mortgages",
            "rmbs_securities",
            "total_loans",
            "cre_loans",
            "past_due_30_89",
            "past_due_90_plus",
            "nonaccrual_loans",
            "oreo",
            "acl_loans",
            "net_income_ann",
            "pretax_op_inc_ann",
            "net_interest_inc_ann",
            "net_charge_offs_ann",
            "deposit_int_exp_ann",
            "total_rbc_ratio",
            "time_dep_over_250k",
            "lt_securities_gt_5y",
            "cd_loans",
            "noninterest_inc_ann",
            "noninterest_exp_ann",
            "provisions_ann",
            "gross_charge_offs_ann",
        ]
        all_quarters.append(df[keep_cols])

    if not all_quarters:
        return pd.DataFrame()

    full_df = pd.concat(all_quarters, ignore_index=True)
    full_df.sort_values(["rssd_id", "report_date"], inplace=True)

    # Derived Regulatory, CAMELS & Brokered-Funding Ratios
    assets = full_df["total_assets"].replace(0, np.nan)
    avg_assets = full_df["avg_total_assets"].replace(0, np.nan).fillna(assets)
    deposits = full_df["total_deposits"].replace(0, np.nan)
    loans = full_df["total_loans"].replace(0, np.nan)
    rwa = full_df["total_rwa"].replace(0, np.nan)
    liab = full_df["total_liabilities"].replace(0, np.nan)

    # Core Capital Ratios
    full_df["cet1_ratio"] = np.where(full_df["total_rwa"] > 0, full_df["cet1_capital"] / rwa, np.nan)
    calc_leverage = full_df["tier1_capital"] / avg_assets
    full_df["tier1_leverage_ratio"] = full_df["reported_t1_leverage"].fillna(calc_leverage)
    full_df["equity_to_assets"] = full_df["total_equity"] / assets

    # Key Metric #5: Unrealized G/L vs. CET1 Capital (fallback to Tier 1 if CET1 not reported) & Adjusted CET1
    cet1_base = full_df["cet1_capital"].replace(0, np.nan).fillna(full_df["tier1_capital"].replace(0, np.nan))
    full_df["unrealized_gl_to_cet1"] = full_df["total_unrealized_gl"] / cet1_base
    full_df["adj_cet1_ratio"] = np.where(
        full_df["total_rwa"] > 0,
        (full_df["cet1_capital"] + full_df["total_unrealized_gl"]) / rwa,
        np.nan,
    )

    # Key Metrics #1, #3, #4: Texas Ratio (Tangible Equity + ACL), Noncurrent Assets / Assets, CRE Concentration
    full_df["npl_amount"] = full_df["nonaccrual_loans"] + full_df["past_due_90_plus"]
    full_df["npa_amount"] = full_df["npl_amount"] + full_df["oreo"]
    tang_cap_plus_acl = (full_df["tangible_equity"] + full_df["acl_loans"]).replace(0, np.nan)
    t1_plus_acl = (full_df["tier1_capital"] + full_df["acl_loans"]).replace(0, np.nan)

    full_df["texas_ratio"] = full_df["npa_amount"] / tang_cap_plus_acl
    full_df["npl_ratio"] = full_df["npl_amount"] / loans
    full_df["npa_to_assets"] = full_df["npa_amount"] / assets
    full_df["early_delinq_ratio"] = full_df["past_due_30_89"] / loans
    full_df["acl_coverage_ratio"] = np.where(
        full_df["npl_amount"] > 0, full_df["acl_loans"] / full_df["npl_amount"], np.nan
    )
    full_df["nco_rate"] = full_df["net_charge_offs_ann"] / loans
    full_df["cre_to_tier1_plus_acl"] = full_df["cre_loans"] / t1_plus_acl
    ndfi_base = full_df["ndfi_loans"].replace(0, np.nan)

    full_df["ndfi_to_equity"]         = full_df["ndfi_loans"] / full_df["total_equity"].replace(0, np.nan)
    full_df["ndfi_mortgage_pct"]      = full_df["ndfi_mortgage"] / ndfi_base
    full_df["ndfi_business_pct"]      = full_df["ndfi_business"] / ndfi_base
    full_df["ndfi_pe_pct"]            = full_df["ndfi_pe"] / ndfi_base
    full_df["ndfi_consumer_pct"]      = full_df["ndfi_consumer"] / ndfi_base
    full_df["ndfi_other_pct"]         = full_df["ndfi_other"] / ndfi_base
    full_df["ndfi_total_exp_to_cap"]  = (
        full_df["ndfi_loans"].fillna(0) + full_df["ndfi_unused_commitments"].fillna(0)
    ) / t1_plus_acl
    
    full_df["cd_to_tier1_plus_acl"] = full_df["cd_loans"] / t1_plus_acl
    total_rev_ann = (
        full_df["net_interest_inc_ann"].fillna(0) + full_df["noninterest_inc_ann"].fillna(0)
    )
    full_df["efficiency_ratio"] = np.where(
        total_rev_ann > 0, full_df["noninterest_exp_ann"] / total_rev_ann, np.nan
    )

    # Earnings, Liquidity, Brokered Funding & Deposit Cost Ratios
    full_df["roa"] = full_df["net_income_ann"] / assets
    full_df["nim"] = full_df["net_interest_inc_ann"] / assets
    full_df["cost_of_deposits"] = full_df["deposit_int_exp_ann"] / deposits
    
    # Wall Street Franchise Profitability & Core Deposit Quality Ratios
    tang_eq = full_df["tangible_equity"].replace(0, np.nan)
    total_rev_ann = (
        full_df["net_interest_inc_ann"].fillna(0)
        + full_df["noninterest_inc_ann"].fillna(0)
    )
    ppnr_ann = total_rev_ann - full_df["noninterest_exp_ann"].fillna(0)

    full_df["rotce"] = full_df["net_income_ann"] / tang_eq
    full_df["ppnr_to_assets"] = ppnr_ann / assets
    full_df["fee_income_ratio"] = np.where(
        total_rev_ann > 0, full_df["noninterest_inc_ann"] / total_rev_ann, np.nan
    )
    full_df["nib_to_deposits"] = full_df["nib_deposits"] / deposits
    
    # Carry forward annual Q4 remittance figures within each bank (up to 3 quarters)
    # so Q1-Q3 views still reflect the bank's latest annual cross-border remittance volume
    full_df["intl_remit_count_latest"] = (
        full_df.groupby("rssd_id")["intl_remit_count"].ffill(limit=3)
    )
    full_df["intl_remit_value_latest"] = (
        full_df.groupby("rssd_id")["intl_remit_value"].ffill(limit=3)
    )

    # International & Trade Finance Composite Totals & Intensity Ratios
    total_loans_base = full_df["total_loans"].replace(0, np.nan)

    full_df["total_trade_lc"] = (
        full_df["comm_lc"].fillna(0)
        + full_df["fin_standby_lc"].fillna(0)
        + full_df["perf_standby_lc"].fillna(0)
    )
    full_df["total_intl_loans"] = (
        full_df["ci_loans_non_us"].fillna(0)
        + full_df["loans_fgn_govt"].fillna(0)
    )
    full_df["total_vostro_deposits"] = (
        full_df["fgn_bank_deposits"].fillna(0)
        + full_df["fgn_govt_deposits"].fillna(0)
    )

    full_df["trade_lc_to_loans"]       = full_df["total_trade_lc"] / total_loans_base
    full_df["comm_lc_to_loans"]        = full_df["comm_lc"] / total_loans_base
    full_df["intl_loans_to_loans"]     = full_df["total_intl_loans"] / total_loans_base
    full_df["fgn_deposits_to_total"]   = full_df["fgn_office_deposits"].fillna(0) / deposits
    full_df["vostro_to_deposits"]      = full_df["total_vostro_deposits"] / deposits
    full_df["nostro_to_assets"]        = full_df["due_from_fgn_banks"].fillna(0) / assets
    
    full_df["liquid_assets"] = full_df["cash_and_due"] + full_df["total_securities"]
    full_df["liquid_assets_ratio"] = full_df["liquid_assets"] / assets
    full_df["loans_to_deposits"] = full_df["total_loans"] / deposits
    full_df["funding_gap"] = full_df["total_loans"] - full_df["total_deposits"]
    full_df["brokered_ratio"] = full_df["brokered_deposits"] / deposits
    full_df["brokered_mat_le_1yr_share"] = np.where(
        full_df["brokered_deposits"] > 0,
        full_df["brokered_mat_le_1yr"] / full_df["brokered_deposits"],
        np.nan,
    )
    full_df["reciprocal_to_deposits"] = full_df["total_reciprocal_deposits"] / deposits
    full_df["reciprocal_deposits"] = full_df["total_reciprocal_deposits"]
    full_df["fhlb_to_assets"] = full_df["fhlb_borrowings"] / assets
    full_df["repos_to_assets"] = full_df["repos"] / assets
    full_df["uninsured_ratio"] = full_df["uninsured_deposits"] / deposits
    full_df["uninsured_to_liquid"] = full_df["uninsured_deposits"] / full_df["liquid_assets"].replace(0, np.nan)

    # Private-Analyst Stress Proxies (Bauer / Weiss / Veribanc Style)
    tang_assets = (full_df["total_assets"] - full_df["intangible_assets"]).replace(0, np.nan)
    full_df["adj_tce_ratio"] = (
        full_df["tangible_equity"] + full_df["total_unrealized_gl"]
    ) / tang_assets
    full_df["liq_to_uninsured"] = (
        full_df["liquid_assets"] / full_df["uninsured_deposits"].replace(0, np.nan)
    )

    # QoQ, YoY & 3-Year (12Q) Growth Metrics (sanitizing +/- inf from zero denominators)
    grp = full_df.groupby("rssd_id")
    full_df["asset_growth_qoq"] = grp["total_assets"].pct_change(1).replace([np.inf, -np.inf], np.nan)
    full_df["asset_growth_yoy"] = grp["total_assets"].pct_change(4).replace([np.inf, -np.inf], np.nan)
    full_df["deposit_growth_qoq"] = grp["total_deposits"].pct_change(1).replace([np.inf, -np.inf], np.nan)
    full_df["deposit_growth_yoy"] = grp["total_deposits"].pct_change(4).replace([np.inf, -np.inf], np.nan)
    full_df["loan_growth_qoq"] = grp["total_loans"].pct_change(1).replace([np.inf, -np.inf], np.nan)
    full_df["loan_growth_yoy"] = grp["total_loans"].pct_change(4).replace([np.inf, -np.inf], np.nan)
    full_df["cre_growth_3yr"] = grp["cre_loans"].pct_change(12).replace([np.inf, -np.inf], np.nan)
    full_df["brokered_growth_qoq"] = grp["brokered_deposits"].pct_change(1).replace([np.inf, -np.inf], np.nan)
    full_df["brokered_growth_yoy"] = grp["brokered_deposits"].pct_change(4).replace([np.inf, -np.inf], np.nan)
    full_df["npa_growth_qoq"] = grp["npa_amount"].pct_change(1).replace([np.inf, -np.inf], np.nan)
    full_df["npa_growth_yoy"] = grp["npa_amount"].pct_change(4).replace([np.inf, -np.inf], np.nan)
    full_df["uninsured_growth_qoq"] = grp["uninsured_deposits"].pct_change(1).replace([np.inf, -np.inf], np.nan)
    full_df["uninsured_growth_yoy"] = grp["uninsured_deposits"].pct_change(4).replace([np.inf, -np.inf], np.nan)

    # Wall Street Operating Leverage (YoY Total Revenue Growth - YoY Noninterest Expense Growth)
    full_df["_total_rev_ann"] = (
        full_df["net_interest_inc_ann"].fillna(0)
        + full_df["noninterest_inc_ann"].fillna(0)
    )
    rev_yoy = grp["_total_rev_ann"].pct_change(4).replace([np.inf, -np.inf], np.nan)
    exp_yoy = grp["noninterest_exp_ann"].pct_change(4).replace([np.inf, -np.inf], np.nan)
    full_df["operating_leverage_yoy"] = rev_yoy - exp_yoy
    
    # 4-Quarter NIM Compression in Basis Points (Current NIM vs. Prior Year Same Quarter)
    full_df["nim_change_4q_bps"] = (full_df["nim"] - grp["nim"].shift(4)) * 10000.0
    
    full_df.drop(columns=["_total_rev_ann"], inplace=True)

    # Methodology 1: Roy's Safety-First Bank Z-Score (8Q rolling ROA volatility with floor)
    rolling_std_roa = grp["roa"].transform(lambda s: s.rolling(8, min_periods=4).std()).clip(lower=0.001)
    full_df["bank_z_score"] = (full_df["roa"] + full_df["equity_to_assets"]) / rolling_std_roa
    full_df["bank_z_score_log"] = np.where(
        full_df["bank_z_score"] > 0, np.log(full_df["bank_z_score"]), np.nan
    )

    # Methodology 2: Modified Altman Z''-Score for Financial Institutions
    x1 = full_df["liquid_assets"] / assets
    x2 = full_df["retained_earnings"] / assets
    x3 = full_df["pretax_op_inc_ann"] / assets
    x4 = full_df["total_equity"] / liab
    full_df["altman_z_prime"] = 6.56 * x1 + 3.26 * x2 + 6.72 * x3 + 1.05 * x4

    # Methodology 3A: Cross-Sectional Peer Z-Scores (1st/99th percentile winsorized & bounded [-10, 10])
    def calc_peer_z(series):
        s_clean = series.replace([np.inf, -np.inf], np.nan)
        q_low, q_high = s_clean.quantile(0.01), s_clean.quantile(0.99)
        clipped = s_clean.clip(q_low, q_high)
        std = clipped.std()
        if pd.isna(std) or std == 0:
            return pd.Series(0.0, index=series.index)
        return ((clipped - clipped.mean()) / std).clip(-10.0, 10.0)

# Asset-Tier Peer Bucketing (G-SIB/Large >$100B, Regional $10B-$100B, Community <$10B)
    full_df["asset_tier"] = np.select(
        [
            full_df["total_assets"] >= 100_000_000,
            full_df["total_assets"] >= 10_000_000,
        ],
        [
            "Large / G-SIB (>$100B)",
            "Regional ($10B-$100B)",
        ],
        default="Community (<$10B)",
    )

    q_grp = full_df.groupby(["report_date", "asset_tier"])

    full_df["z_peer_cet1"] = q_grp["cet1_ratio"].transform(calc_peer_z)
    full_df["z_peer_leverage"] = q_grp["tier1_leverage_ratio"].transform(calc_peer_z)
    full_df["z_peer_npa"] = q_grp["npa_to_assets"].transform(calc_peer_z)
    full_df["z_peer_texas"] = q_grp["texas_ratio"].transform(calc_peer_z)
    full_df["z_peer_cre"] = q_grp["cre_to_tier1_plus_acl"].transform(calc_peer_z)
    full_df["z_peer_roa"] = q_grp["roa"].transform(calc_peer_z)
    full_df["z_peer_liquidity"] = q_grp["liquid_assets_ratio"].transform(calc_peer_z)
    full_df["z_peer_uninsured"] = q_grp["uninsured_ratio"].transform(calc_peer_z)

    # Composite CAMELS Distress Z-Score (Higher positive = greater distress)
    cap_z = full_df["z_peer_cet1"].fillna(full_df["z_peer_leverage"])
    camels_components = pd.concat([
        -cap_z,
        full_df["z_peer_npa"],
        full_df["z_peer_texas"],
        -full_df["z_peer_roa"],
        -full_df["z_peer_liquidity"],
        full_df["z_peer_uninsured"],
    ], axis=1)
    full_df["composite_camels_z"] = camels_components.mean(axis=1, skipna=True)
    full_df["camels_z_components"] = camels_components.notna().sum(axis=1)

    # Methodology 3B: Bank-Specific 12-Quarter Rolling Z-Scores (with volatility floor & [-10, 10] clip)
    def calc_rolling_z(series, min_std=0.001):
        s_clean = series.replace([np.inf, -np.inf], np.nan)
        r_mean = s_clean.rolling(12, min_periods=4).mean()
        r_std = s_clean.rolling(12, min_periods=4).std().clip(lower=min_std)
        return ((s_clean - r_mean) / r_std).clip(-10.0, 10.0)

    full_df["z_hist_npl"] = grp["npl_ratio"].transform(lambda s: calc_rolling_z(s, min_std=0.0005))
    full_df["z_hist_delinq"] = grp["early_delinq_ratio"].transform(lambda s: calc_rolling_z(s, min_std=0.0005))
    full_df["z_hist_uninsured_qoq"] = grp["uninsured_growth_qoq"].transform(lambda s: calc_rolling_z(s, min_std=0.01))
    full_df["z_hist_brokered"] = grp["brokered_ratio"].transform(lambda s: calc_rolling_z(s, min_std=0.001))
    full_df["z_hist_roa"] = grp["roa"].transform(lambda s: calc_rolling_z(s, min_std=0.001))

    # Methodology 4: FDIC SCOR Proxy (12-Factor Quarterly Downgrade Risk Index, 0-100)
    full_df["scor_equity"] = full_df["total_equity"] / assets
    full_df["scor_reserves"] = full_df["acl_loans"] / assets
    full_df["scor_pd_30_89"] = full_df["past_due_30_89"] / assets
    full_df["scor_pd_90_plus"] = full_df["past_due_90_plus"] / assets
    full_df["scor_nonaccrual"] = full_df["nonaccrual_loans"] / assets
    full_df["scor_oreo"] = full_df["oreo"] / assets
    full_df["scor_chargeoffs"] = full_df["gross_charge_offs_ann"] / assets
    full_df["scor_provisions"] = full_df["provisions_ann"] / assets
    full_df["scor_pretax_inc"] = full_df["pretax_op_inc_ann"] / assets
    full_df["scor_volatile_liab"] = (
        full_df["brokered_deposits"].fillna(0)
        + full_df["fhlb_borrowings"].fillna(0)
        + full_df["repos"].fillna(0)
        + full_df["time_dep_over_250k"].fillna(0)
    ) / assets
    full_df["scor_liquid_assets"] = full_df["liquid_assets_ratio"]
    full_df["scor_loans_lt_sec"] = (
        full_df["total_loans"].fillna(0) + full_df["lt_securities_gt_5y"].fillna(0)
    ) / assets

    SCOR_WEIGHTS = {
        "scor_equity": -1.5,
        "scor_liquid_assets": -1.0,
        "scor_pretax_inc": -1.2,
        "scor_reserves": 0.8,
        "scor_pd_30_89": 1.0,
        "scor_pd_90_plus": 1.2,
        "scor_nonaccrual": 1.5,
        "scor_oreo": 1.0,
        "scor_chargeoffs": 1.2,
        "scor_provisions": 1.2,
        "scor_volatile_liab": 1.0,
        "scor_loans_lt_sec": 0.6,
    }

    def calc_scor_proxy(group):
        z_sum = pd.Series(0.0, index=group.index)
        w_sum = 0.0
        for col, weight in SCOR_WEIGHTS.items():
            s = group[col].replace([np.inf, -np.inf], np.nan)
            std = s.std(ddof=0)
            if pd.notna(std) and std > 0:
                z = ((s - s.mean()) / std).clip(-4.0, 4.0).fillna(0.0)
                z_sum += z * weight
                w_sum += abs(weight)
        comp_z = z_sum / w_sum if w_sum > 0 else 0.0
        return (1.0 / (1.0 + np.exp(-(comp_z * 2.2 - 1.5)))) * 100.0

    full_df["scor_proxy_score"] = (
        full_df.groupby(["report_date", "asset_tier"], group_keys=False).apply(calc_scor_proxy)
    )

    return full_df


# ============================================================
# PART 2: DIGITAL-ASSET BANKS + REGULATED USD STABLECOINS
# ============================================================
def extract_digital_rail_banks(call_report_df):
    """Automatically extracts digital-asset & tokenized-deposit banks (e.g., Erebor Bank)
    from the loaded FFIEC Call Report data by FDIC Cert Number or name keywords.
    """
    if call_report_df.empty:
        return pd.DataFrame()

    known_digital_certs = {
        59378: ("EREBOR", "Deposit Token / Digital Bank", "OCC / FDIC"),
        59315: ("ANCHORAGE", "Deposit Token / Trust Bank", "OCC"),
        59337: ("CUSTODIA", "Deposit Token / SPDI", "State"),
        34444: ("CUBI-CBIT", "Deposit Token Network", "Fed / PA"),
    }
    name_keywords = "EREBOR|ANCHORAGE DIGITAL|CUSTODIA|DIGITAL CURRENCY BANK|PAXOS"

    df_sub = call_report_df.copy()
    df_sub["cert_int"] = pd.to_numeric(df_sub["cert_number"], errors="coerce")
    name_upper = df_sub["bank_name"].fillna("").str.upper()

    mask = df_sub["cert_int"].isin(known_digital_certs.keys()) | (
        name_upper.str.contains(name_keywords, regex=True)
    )
    matched = df_sub[mask].copy()
    if matched.empty:
        return pd.DataFrame()

    matched.sort_values(["rssd_id", "report_date"], inplace=True)
    matched["circulating_balance"] = matched["total_deposits"] * 1000.0

    grp = matched.groupby("rssd_id")
    q_diff = grp["circulating_balance"].diff().fillna(matched["circulating_balance"])
    matched["gross_issuances_qoq"] = q_diff.clip(lower=0.0)
    matched["gross_redemptions_qoq"] = (-q_diff).clip(lower=0.0)

    def map_meta(row):
        cert = row["cert_int"]
        if cert in known_digital_certs:
            return pd.Series(known_digital_certs[cert])
        clean_sym = str(row["bank_name"]).split()[0].upper()
        return pd.Series((clean_sym, "Deposit Token / Digital Bank", "OCC / FDIC"))

    matched[["symbol", "charter_type", "regulator"]] = matched.apply(map_meta, axis=1)
    matched["issuer"] = (
        matched["bank_name"]
        + " (Cert #"
        + matched["cert_int"].fillna(0).astype(int).astype(str)
        + ")"
    )

    cols = [
        "report_date", "symbol", "issuer", "charter_type", "regulator",
        "circulating_balance", "gross_issuances_qoq", "gross_redemptions_qoq",
    ]
    return matched[cols].copy()


def fetch_stablecoin_history(call_report_df):
    """Fetches regulated bank/trust USD stablecoins from DefiLlama and merges them
    with FFIEC digital-rail banks and any optional deposit_tokens_manual.csv rows.
    """
    regulated_usd_tokens = {
        "USDC": ("Circle", "National Trust Bank", "OCC"),
        "RLUSD": ("Standard Custody (Ripple)", "State Trust Company", "NYDFS"),
        "USDG": ("Paxos Trust Company", "National / State Trust", "OCC / NYDFS"),
        "PYUSD": ("Paxos Trust Company (PayPal)", "National / State Trust", "OCC / NYDFS"),
        "USDP": ("Paxos Trust Company", "National / State Trust", "OCC / NYDFS"),
        "SOFID": ("SoFi Bank, N.A.", "National Bank", "OCC / Fed"),
        "USDTB": ("Anchorage Digital Bank, N.A.", "National Bank", "OCC"),
        "USAT": ("Anchorage Digital Bank, N.A.", "National Bank", "OCC"),
        "GUSD": ("Gemini Trust Company", "State Trust Company", "NYDFS"),
    }

    quarterly_records = []

    try:
        catalog_url = "https://stablecoins.llama.fi/stablecoins?includePrices=true"
        cat_resp = requests.get(catalog_url, timeout=30)
        cat_resp.raise_for_status()
        pegged_assets = cat_resp.json().get("peggedAssets", [])

        symbol_to_id = {}
        for asset in pegged_assets:
            sym = asset.get("symbol", "").upper()
            if sym in regulated_usd_tokens and asset.get("pegType") == "peggedUSD":
                symbol_to_id[sym] = asset["id"]

        for symbol, (issuer, charter_type, regulator) in regulated_usd_tokens.items():
            asset_id = symbol_to_id.get(symbol)
            if not asset_id:
                continue

            print(f"Fetching historical supply for {symbol} ({issuer})...")
            url = f"https://stablecoins.llama.fi/stablecoin/{asset_id}"
            resp = requests.get(url, timeout=30)
            if resp.status_code != 200:
                continue

            tokens_history = resp.json().get("tokens", [])
            daily_rows = []
            for entry in tokens_history:
                dt = pd.to_datetime(int(entry["date"]), unit="s", utc=True).tz_localize(None)
                usd_supply = entry.get("circulating", {}).get("peggedUSD", 0)
                daily_rows.append({"date": dt, "circulating_usd": usd_supply})

            if not daily_rows:
                continue

            ddf = pd.DataFrame(daily_rows).sort_values("date").drop_duplicates("date", keep="last")
            ddf["daily_change"] = ddf["circulating_usd"].diff().fillna(0.0)
            ddf["daily_issuance"] = ddf["daily_change"].clip(lower=0.0)
            ddf["daily_redemption"] = (-ddf["daily_change"]).clip(lower=0.0)
            ddf["quarter_end"] = ddf["date"].dt.to_period("Q").dt.end_time.dt.date

            q_agg = (
                ddf.groupby("quarter_end")
                .agg(
                    circulating_balance=("circulating_usd", "last"),
                    gross_issuances_qoq=("daily_issuance", "sum"),
                    gross_redemptions_qoq=("daily_redemption", "sum"),
                )
                .reset_index()
            )
            q_agg["report_date"] = q_agg["quarter_end"].astype(str)
            q_agg["symbol"] = symbol
            q_agg["issuer"] = issuer
            q_agg["charter_type"] = charter_type
            q_agg["regulator"] = regulator
            quarterly_records.append(q_agg.drop(columns=["quarter_end"]))
            time.sleep(0.5)
    except Exception as exc:
        print(f"Warning during DefiLlama fetch: {exc}")

    # Automatically extract Erebor Bank & digital-asset banks from FFIEC Call Reports
    ffiec_digital_df = extract_digital_rail_banks(call_report_df)
    if not ffiec_digital_df.empty:
        print(f"Extracted {len(ffiec_digital_df)} digital-rail bank quarter records from FFIEC data.")
        quarterly_records.append(ffiec_digital_df)

    # Optional: Merge any manual Deposit Token CSV disclosures
    if os.path.exists("deposit_tokens_manual.csv"):
        manual_df = pd.read_csv("deposit_tokens_manual.csv")
        quarterly_records.append(manual_df)

    if not quarterly_records:
        return pd.DataFrame()

    st_df = pd.concat(quarterly_records, ignore_index=True)
    st_df.sort_values(["symbol", "report_date"], inplace=True)

    st_grp = st_df.groupby("symbol")
    st_df["net_issuance_qoq"] = st_grp["circulating_balance"].diff(1)
    st_df["net_issuance_yoy"] = st_grp["circulating_balance"].diff(4)
    st_df["balance_growth_qoq"] = st_grp["circulating_balance"].pct_change(1).replace([np.inf, -np.inf], np.nan)
    st_df["balance_growth_yoy"] = st_grp["circulating_balance"].pct_change(4).replace([np.inf, -np.inf], np.nan)
    st_df["issuance_growth_qoq"] = st_grp["gross_issuances_qoq"].pct_change(1).replace([np.inf, -np.inf], np.nan)
    st_df["redemption_growth_qoq"] = st_grp["gross_redemptions_qoq"].pct_change(1).replace([np.inf, -np.inf], np.nan)
    st_df["redemption_to_supply_ratio"] = np.where(
        st_df["circulating_balance"] > 0,
        st_df["gross_redemptions_qoq"] / st_df["circulating_balance"],
        np.nan,
    )
    return st_df


# ============================================================
# PART 3A: HOLDING COMPANIES MASTER TABLE
# ============================================================
def build_holding_companies_table(bhc_ids_from_calls):
    records = {}
    for pid in bhc_ids_from_calls:
        if pd.notna(pid) and int(pid) > 0:
            records[int(pid)] = {
                "parent_rssd_id": int(pid),
                "bhc_name": None,
                "bhc_street": None,
                "bhc_city": None,
                "bhc_state": None,
                "bhc_zip": None,
                "entity_type": None,
                "lei": None,
                "permco": None,
                "ticker": None,
                "sec_cik": None,
            }
    if not records:
        return pd.DataFrame()

    # 1. Enrich from FFIEC NIC Attributes CSVs (LEI, Headquarters, Entity Type)
    for csv_file in sorted(BHC_DIR.glob("*ATTRIBUTES*.*")):
        nic = pd.read_csv(csv_file, low_memory=False)
        nic.columns = [c.strip().upper().lstrip("#") for c in nic.columns]
        if "ID_RSSD" not in nic.columns:
            continue
        nic["ID_RSSD"] = pd.to_numeric(nic["ID_RSSD"], errors="coerce")
        for _, row in nic[nic["ID_RSSD"].isin(records.keys())].iterrows():
            pid = int(row["ID_RSSD"])
            records[pid]["bhc_name"] = row.get("NM_LGL") or records[pid]["bhc_name"]
            records[pid]["bhc_street"] = row.get("STREET_LINE1")
            records[pid]["bhc_city"] = row.get("CITY")
            records[pid]["bhc_state"] = row.get("STATE_ABBR_NM")
            records[pid]["bhc_zip"] = (
                str(row.get("ZIP_CD", "")).strip()[:5]
                if pd.notna(row.get("ZIP_CD"))
                else None
            )
            records[pid]["entity_type"] = row.get("ENTITY_TYPE")
            lei_val = str(row.get("ID_LEI", "")).strip()
            if len(lei_val) == 20 and lei_val != "0" * 20:
                records[pid]["lei"] = lei_val

    bhc_df = pd.DataFrame(list(records.values()))

    # 2. Enrich PERMCO from NY Fed CRSP-FRB Link
    nyfed_file = BHC_DIR / "crsp_frb_link.csv"
    if nyfed_file.exists():
        link = pd.read_csv(nyfed_file, low_memory=False)
        link.columns = [c.strip().lower() for c in link.columns]
        if "entity" in link.columns and "permco" in link.columns:
            link["entity"] = pd.to_numeric(link["entity"], errors="coerce")
            link = link.sort_values("dt_end", ascending=False).drop_duplicates("entity")
            bhc_df["permco"] = bhc_df["parent_rssd_id"].map(
                dict(zip(link["entity"], link["permco"]))
            )

    # 3. Enrich Ticker & 10-digit SEC CIK from SEC EDGAR JSON
    sec_file = BHC_DIR / "sec_company_tickers.json"
    if sec_file.exists():
        sec_raw = json.loads(sec_file.read_text(encoding="utf-8"))
        sec_lookup = {}
        for item in sec_raw.values():
            clean_title = (
                str(item.get("title", ""))
                .upper()
                .replace(",", "")
                .replace(".", "")
                .replace(" CORP", "")
                .replace(" CORPORATION", "")
                .replace(" INC", "")
                .replace(" & CO", "")
                .strip()
            )
            sec_lookup[clean_title] = (
                item.get("ticker"),
                str(item.get("cik_str", "")).zfill(10),
            )

        for idx, row in bhc_df.iterrows():
            if pd.notna(row["bhc_name"]):
                clean_bhc = (
                    str(row["bhc_name"])
                    .upper()
                    .replace(",", "")
                    .replace(".", "")
                    .replace(" CORP", "")
                    .replace(" CORPORATION", "")
                    .replace(" INC", "")
                    .replace(" & CO", "")
                    .strip()
                )
                if clean_bhc in sec_lookup:
                    bhc_df.at[idx, "ticker"], bhc_df.at[idx, "sec_cik"] = sec_lookup[clean_bhc]

    return bhc_df


# ============================================================
# PART 3B: BHC QUARTERLY METRICS (FR Y-9C)
# ============================================================
def _s(df, *cols):
    for c in cols:
        if c in df.columns:
            s = df[c].iloc[:, 0] if isinstance(df[c], pd.DataFrame) else df[c]
            return pd.to_numeric(s, errors="coerce")
    return pd.Series(np.nan, index=df.index, dtype="float64")


def build_bhc_quarterly_metrics():
    import zipfile

    for zf_path in sorted(BHC_DIR.glob("*.ZIP")) + sorted(BHC_DIR.glob("*.zip")):
        name_up = zf_path.stem.upper()
        target_dir = (
            (BHC_DIR / name_up.replace("BHCF", ""))
            if name_up.startswith("BHCF")
            else BHC_DIR
        )
        if target_dir == BHC_DIR or not target_dir.exists():
            target_dir.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(zf_path, "r") as zf:
                zf.extractall(target_dir)

    frames = []
    for q_dir in sorted(BHC_DIR.glob("20*")):
        q = q_dir.name
        rdate = f"{q[:4]}-{q[4:6]}-{q[6:8]}"
        files = list(q_dir.glob("*.txt")) + list(q_dir.glob("*.TXT"))
        if not files:
            continue

        with open(files[0], "r", encoding="latin1", errors="ignore") as fh:
            first_line = fh.readline()
        delim = "^" if "^" in first_line else ("\t" if "\t" in first_line else ",")
        raw = pd.read_csv(
            files[0],
            sep=delim,
            encoding="latin1",
            quoting=3,
            on_bad_lines="skip",
            low_memory=False,
        )

        raw.columns = [str(c).strip().upper() for c in raw.columns]
        if "RSSD9001" not in raw.columns:
            continue

        df = pd.DataFrame()
        df["parent_rssd_id"] = pd.to_numeric(raw["RSSD9001"], errors="coerce")
        df["report_date"] = rdate
        df["total_assets"] = _s(raw, "BHCK2170")
        df["total_liabilities"] = _s(raw, "BHCK2948")
        df["total_equity"] = _s(raw, "BHCK3210")
        df["total_deposits"] = _s(raw, "BHDM6631", "BHDM6636")
        df["total_loans"] = _s(raw, "BHCKB528", "BHCK2122")
        cet1_cap = _s(raw, "BHCAP859")
        df["cet1_ratio"] = cet1_cap / _s(raw, "BHCAA223").replace(0, np.nan)
        df["tier1_leverage_ratio"] = _s(raw, "BHCAA224") / 100.0

        nonacc = _s(raw, "BHCK1403", "BHCK5525").fillna(0)
        pd90 = _s(raw, "BHCK1407", "BHCK5526").fillna(0)
        oreo = _s(raw, "BHCK2150").fillna(0)
        acl = _s(raw, "BHCK3123").fillna(0)
        tang_eq = df["total_equity"] - _s(raw, "BHCK2143", "BHCK3163").fillna(0)

        npa = nonacc + pd90 + oreo
        df["npa_to_assets"] = npa / df["total_assets"].replace(0, np.nan)
        df["npl_ratio"] = (nonacc + pd90) / df["total_loans"].replace(0, np.nan)
        df["texas_ratio"] = npa / (tang_eq + acl).replace(0, np.nan)
        df["ytd_ni"] = _s(raw, "BHCK4340")
        df["ytd_pretax"] = _s(raw, "BHCK4301")
        df["retained_earnings_to_assets"] = _s(raw, "BHCK3632") / df["total_assets"].replace(0, np.nan)
        df["equity_to_assets"] = df["total_equity"] / df["total_assets"].replace(0, np.nan)

        cash_afs = (
            _s(raw, "BHCK0081").fillna(0)
            + _s(raw, "BHCK0071").fillna(0)
            + _s(raw, "BHCK1773").fillna(0)
        )
        df["liquid_assets_ratio"] = cash_afs / df["total_assets"].replace(0, np.nan)
        cre = (
            _s(raw, "BHCKF158").fillna(0)
            + _s(raw, "BHCKF159").fillna(0)
            + _s(raw, "BHDM1460").fillna(0)
            + _s(raw, "BHCKF161").fillna(0)
        )
        df["cre_to_tier1_plus_acl"] = cre / (_s(raw, "BHCA8274") + acl).replace(0, np.nan)
        df["ndfi_loans"] = _s(raw, "BHCKJ454")
        df["afs_unrealized_gl"] = _s(raw, "BHCK1773") - _s(raw, "BHCK1772")
        df["htm_unrealized_gl"] = _s(raw, "BHCK1771") - _s(raw, "BHCK1754")
        df["unrealized_gl_to_cet1"] = (
            df["afs_unrealized_gl"].fillna(0) + df["htm_unrealized_gl"].fillna(0)
        ) / cet1_cap.replace(0, np.nan)
        df["res_1_4_mortgages"] = (
            _s(raw, "BHDM1797").fillna(0)
            + _s(raw, "BHDM5367").fillna(0)
            + _s(raw, "BHDM5368").fillna(0)
        )
        df["rmbs_securities"] = (
            _s(raw, "BHCKG300").fillna(0)
            + _s(raw, "BHCKG304").fillna(0)
            + _s(raw, "BHCKG308").fillna(0)
            + _s(raw, "BHCKG312").fillna(0)
            + _s(raw, "BHCKG316").fillna(0)
            + _s(raw, "BHCKG320").fillna(0)
        )

        # ---- FR Y-9LP: Parent Company Only Balance Sheet (Schedule PC) & Income (Schedule PI) ----
        df["parent_cash"] = _s(raw, "BHCP5993").fillna(0) + _s(raw, "BHCP0010").fillna(0)
        parent_inv_subs = (
            _s(raw, "BHCP3239").fillna(0)  # Equity investments in bank subsidiaries
            + _s(raw, "BHCP1273").fillna(0)  # Equity investments in nonbank subsidiaries
            + _s(raw, "BHCP0201").fillna(0)  # Equity investments in subsidiary BHCs
        )
        df["parent_total_equity"] = _s(raw, "BHCP3210")
        parent_debt = (
            _s(raw, "BHCP2309").fillna(0)  # Commercial paper
            + _s(raw, "BHCP2332").fillna(0)  # Other short-term borrowings
            + _s(raw, "BHCP0368").fillna(0)  # Other borrowed money (>1 yr)
            + _s(raw, "BHCP4062").fillna(0)  # Subordinated notes & debentures
        )
        parent_eq_base = df["parent_total_equity"].replace(0, np.nan)
        df["double_leverage_ratio"] = np.where(parent_inv_subs > 0, parent_inv_subs / parent_eq_base, np.nan)
        df["parent_debt_to_equity"] = parent_debt / parent_eq_base

        # Consolidated Adjusted TCE (Mark-to-Market Solvency Proxy)
        tang_assets = (df["total_assets"] - _s(raw, "BHCK2143", "BHCK3163").fillna(0)).replace(0, np.nan)
        df["bhc_adj_tce_ratio"] = (
            tang_eq + df["afs_unrealized_gl"].fillna(0) + df["htm_unrealized_gl"].fillna(0)
        ) / tang_assets

        # Schedule PI (YTD -> Annualized)
        m_num = int(q[4:6])
        ann_f = 12.0 / m_num if m_num in (3, 6, 9, 12) else 1.0
        p_div_bank = _s(raw, "BHCP0508")
        p_op_inc = _s(raw, "BHCP4000").replace(0, np.nan)
        p_op_exp_ann = (_s(raw, "BHCP4130") * ann_f).replace(0, np.nan)

        df["sub_dividend_reliance"] = p_div_bank / p_op_inc
        df["parent_cash_runway_yrs"] = np.where(
            p_op_exp_ann > 0, df["parent_cash"] / p_op_exp_ann, np.nan
        )

        frames.append(df.dropna(subset=["parent_rssd_id"]))

    if not frames:
        return pd.DataFrame()

    bhc = pd.concat(frames, ignore_index=True).sort_values(["parent_rssd_id", "report_date"])
    bhc["year"] = bhc["report_date"].str[:4]
    bhc["q_ni"] = (
        bhc.groupby(["parent_rssd_id", "year"])["ytd_ni"]
        .diff()
        .fillna(bhc["ytd_ni"])
    )
    bhc["roa"] = (bhc["q_ni"] * 4.0) / bhc["total_assets"].replace(0, np.nan)
    roa_std = (
        bhc.groupby("parent_rssd_id")["roa"]
        .transform(lambda s: s.rolling(8, min_periods=4).std())
        .clip(lower=0.001)
    )
    bhc["bank_z_score"] = (bhc["roa"] + bhc["equity_to_assets"]) / roa_std
    bhc.drop(columns=["year", "ytd_ni", "ytd_pretax"], inplace=True)
    return bhc


# ============================================================
# PART 3C: WRITE ALL TABLES TO SQLITE
# ============================================================
if __name__ == "__main__":
    full_df = build_call_report_data()
    if full_df.empty:
        raise SystemExit("No Call Report data processed. Check raw_data/ folder.")

    stablecoin_df = fetch_stablecoin_history(full_df)

    banks_table = (
        full_df.sort_values("report_date")
        .groupby("rssd_id", as_index=False)
        .last()[[
            "rssd_id",
            "cert_number",
            "parent_rssd_id",
            "bank_name",
            "street_address",
            "state",
            "zip_code",
        ]]
        .sort_values("bank_name")
    )
    metrics_table = full_df.drop(
        columns=[
            "cert_number",
            "parent_rssd_id",
            "bank_name",
            "street_address",
            "state",
            "zip_code",
        ]
    )

    bhc_ids = full_df["parent_rssd_id"].dropna().unique()
    bhc_master_df = build_holding_companies_table(bhc_ids)
    bhc_metrics_df = build_bhc_quarterly_metrics()

    with sqlite3.connect(DB_PATH) as conn:
        banks_table.to_sql("banks", conn, if_exists="replace", index=False)
        metrics_table.to_sql("quarterly_metrics", conn, if_exists="replace", index=False)
        conn.execute(
            "CREATE INDEX idx_metrics_rssd_date ON quarterly_metrics(rssd_id, report_date);"
        )
        conn.execute(
            "CREATE INDEX idx_metrics_date_camels ON quarterly_metrics(report_date, composite_camels_z);"
        )
        conn.execute(
            "CREATE INDEX idx_metrics_date_hist_npl ON quarterly_metrics(report_date, z_hist_npl);"
        )
        conn.execute(
            "CREATE INDEX idx_metrics_date_texas ON quarterly_metrics(report_date, texas_ratio);"
        )
        conn.execute(
            "CREATE INDEX idx_metrics_date_ltd ON quarterly_metrics(report_date, loans_to_deposits);"
        )
        conn.execute(
            "CREATE INDEX idx_metrics_date_brokered ON quarterly_metrics(report_date, brokered_ratio);"
        )

        if not stablecoin_df.empty:
            stablecoin_df.to_sql("stablecoin_metrics", conn, if_exists="replace", index=False)
            conn.execute(
                "CREATE INDEX idx_stable_symbol_date ON stablecoin_metrics(symbol, report_date);"
            )

        if not bhc_master_df.empty:
            bhc_master_df.to_sql("holding_companies", conn, if_exists="replace", index=False)
            conn.execute("CREATE INDEX idx_bhc_pk ON holding_companies(parent_rssd_id);")

        if not bhc_metrics_df.empty:
            bhc_metrics_df.to_sql("bhc_quarterly_metrics", conn, if_exists="replace", index=False)
            conn.execute(
                "CREATE INDEX idx_bhc_metrics ON bhc_quarterly_metrics(parent_rssd_id, report_date);"
            )

        conn.execute("VACUUM;")
        conn.execute("ANALYZE;")

    print(f"Database build complete! Saved to {DB_PATH}")
