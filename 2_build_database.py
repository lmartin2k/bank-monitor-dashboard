import glob
import os
import sqlite3
import time
import numpy as np
import pandas as pd
import requests

DB_PATH = "call_reports.db"

# ============================================================
# PART 1: FFIEC CALL REPORT LOADER & CAMELS METRICS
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


def get_col(frame, rcfd_code, rcon_code):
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
    return s1.fillna(s2).fillna(0.0)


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
        rcc = load_schedule(q_folder, "Schedule RCC")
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

        for sched in [rc, rcc, rcn, rco, rcr, ri]:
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
        df["total_liabilities"] = get_col(df, "RCFD2948", "RCON2948")
        df["total_equity"] = get_col(df, "RCFD3210", "RCON3210")
        df["retained_earnings"] = get_col(df, "RCFD3632", "RCON3632")
        df["tier1_capital"] = get_col(df, "RCFA8274", "RCOA8274")
        df["cet1_capital"] = get_col(df, "RCFAP859", "RCOAP859")
        df["total_rwa"] = get_col(df, "RCFAA223", "RCOAA223")

        # Liquidity & Funding (RC & RC-E)
        df["cash_and_due"] = get_col(df, "RCFD0010", "RCON0010") + get_col(df, "RCFD0071", "RCON0071")
        df["total_securities"] = get_col(df, "RCFD1754", "RCON1754") + get_col(df, "RCFD1773", "RCON1773")
        df["total_deposits"] = get_col(df, "RCON2200", "RCON2200")
        df["brokered_deposits"] = get_col(df, "RCON2365", "RCON2365")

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

        # Credit Quality & CRE (RC-C & RC-N)
        df["total_loans"] = get_col(df, "RCFD2122", "RCON2122")
        df["cre_loans"] = (
            get_col(df, "RCFDF158", "RCONF158")
            + get_col(df, "RCFDF159", "RCONF159")
            + get_col(df, "RCFD1460", "RCON1460")
            + get_col(df, "RCFDF161", "RCONF161")
        )
        df["past_due_30_89"] = get_col(df, "RCFD1406", "RCON1406")
        df["past_due_90_plus"] = get_col(df, "RCFD1407", "RCON1407")
        df["nonaccrual_loans"] = get_col(df, "RCFD1403", "RCON1403")
        df["oreo"] = get_col(df, "RCFD2150", "RCON2150")
        df["acl_loans"] = get_col(df, "RCFD3123", "RCON3123")

        # Earnings (Schedule RI - YTD figures annualized based on quarter)
        month_num = int(q_date[4:6])
        ann_factor = 12.0 / month_num if month_num in (3, 6, 9, 12) else 1.0
        df["net_income_ann"] = get_col(df, "RIAD4340", "RIAD4340") * ann_factor
        df["pretax_op_inc_ann"] = get_col(df, "RIAD4301", "RIAD4301") * ann_factor
        df["net_interest_inc_ann"] = get_col(df, "RIAD4074", "RIAD4074") * ann_factor
        df["net_charge_offs_ann"] = (
            get_col(df, "RIAD4635", "RIAD4635") - get_col(df, "RIAD4605", "RIAD4605")
        ) * ann_factor

        keep_cols = [
            "rssd_id", "cert_number", "bank_name", "state", "report_date",
            "total_assets", "total_liabilities", "total_equity", "retained_earnings",
            "tier1_capital", "cet1_capital", "total_rwa",
            "cash_and_due", "total_securities", "total_deposits", "brokered_deposits",
            "uninsured_deposits", "insured_deposits",
            "total_loans", "cre_loans", "past_due_30_89", "past_due_90_plus",
            "nonaccrual_loans", "oreo", "acl_loans",
            "net_income_ann", "pretax_op_inc_ann", "net_interest_inc_ann", "net_charge_offs_ann",
        ]
        all_quarters.append(df[keep_cols])

    if not all_quarters:
        return pd.DataFrame()

    full_df = pd.concat(all_quarters, ignore_index=True)
    full_df.sort_values(["rssd_id", "report_date"], inplace=True)

    # Derived CAMELS Ratios
    assets = full_df["total_assets"].replace(0, np.nan)
    deposits = full_df["total_deposits"].replace(0, np.nan)
    loans = full_df["total_loans"].replace(0, np.nan)
    rwa = full_df["total_rwa"].replace(0, np.nan)
    liab = full_df["total_liabilities"].replace(0, np.nan)

    full_df["cet1_ratio"] = np.where(full_df["total_rwa"] > 0, full_df["cet1_capital"] / rwa, np.nan)
    full_df["tier1_leverage_ratio"] = full_df["tier1_capital"] / assets
    full_df["equity_to_assets"] = full_df["total_equity"] / assets

    full_df["npl_amount"] = full_df["nonaccrual_loans"] + full_df["past_due_90_plus"]
    full_df["npa_amount"] = full_df["npl_amount"] + full_df["oreo"]
    cap_plus_acl = (full_df["total_equity"] + full_df["acl_loans"]).replace(0, np.nan)
    t1_plus_acl = (full_df["tier1_capital"] + full_df["acl_loans"]).replace(0, np.nan)

    full_df["texas_ratio"] = full_df["npa_amount"] / cap_plus_acl
    full_df["npl_ratio"] = full_df["npl_amount"] / loans
    full_df["npa_to_assets"] = full_df["npa_amount"] / assets
    full_df["early_delinq_ratio"] = full_df["past_due_30_89"] / loans
    full_df["acl_coverage_ratio"] = np.where(
        full_df["npl_amount"] > 0, full_df["acl_loans"] / full_df["npl_amount"], np.nan
    )
    full_df["nco_rate"] = full_df["net_charge_offs_ann"] / loans
    full_df["cre_to_tier1_plus_acl"] = full_df["cre_loans"] / t1_plus_acl

    full_df["roa"] = full_df["net_income_ann"] / assets
    full_df["nim"] = full_df["net_interest_inc_ann"] / assets
    full_df["liquid_assets"] = full_df["cash_and_due"] + full_df["total_securities"]
    full_df["liquid_assets_ratio"] = full_df["liquid_assets"] / assets
    full_df["loans_to_deposits"] = full_df["total_loans"] / deposits
    full_df["brokered_ratio"] = full_df["brokered_deposits"] / deposits
    full_df["uninsured_ratio"] = full_df["uninsured_deposits"] / deposits
    full_df["uninsured_to_liquid"] = full_df["uninsured_deposits"] / full_df["liquid_assets"].replace(0, np.nan)

    # QoQ & YoY Growth Metrics (sanitizing +/- inf from zero denominators)
    grp = full_df.groupby("rssd_id")
    full_df["asset_growth_qoq"] = grp["total_assets"].pct_change(1).replace([np.inf, -np.inf], np.nan)
    full_df["asset_growth_yoy"] = grp["total_assets"].pct_change(4).replace([np.inf, -np.inf], np.nan)
    full_df["brokered_growth_qoq"] = grp["brokered_deposits"].pct_change(1).replace([np.inf, -np.inf], np.nan)
    full_df["brokered_growth_yoy"] = grp["brokered_deposits"].pct_change(4).replace([np.inf, -np.inf], np.nan)
    full_df["npa_growth_qoq"] = grp["npa_amount"].pct_change(1).replace([np.inf, -np.inf], np.nan)
    full_df["npa_growth_yoy"] = grp["npa_amount"].pct_change(4).replace([np.inf, -np.inf], np.nan)
    full_df["uninsured_growth_qoq"] = grp["uninsured_deposits"].pct_change(1).replace([np.inf, -np.inf], np.nan)
    full_df["uninsured_growth_yoy"] = grp["uninsured_deposits"].pct_change(4).replace([np.inf, -np.inf], np.nan)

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

    q_grp = full_df.groupby("report_date")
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
    full_df["composite_camels_z"] = (
        -cap_z
        + full_df["z_peer_npa"]
        + full_df["z_peer_texas"]
        - full_df["z_peer_roa"]
        - full_df["z_peer_liquidity"]
        + full_df["z_peer_uninsured"]
    ) / 6.0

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
# PART 3: WRITE ALL TABLES TO SQLITE
# ============================================================
if __name__ == "__main__":
    full_df = build_call_report_data()
    if full_df.empty:
        raise SystemExit("No Call Report data processed. Check raw_data/ folder.")

    stablecoin_df = fetch_stablecoin_history(full_df)

    banks_table = (
        full_df[["rssd_id", "cert_number", "bank_name", "state"]]
        .drop_duplicates("rssd_id")
        .sort_values("bank_name")
    )
    metrics_table = full_df.drop(columns=["cert_number", "bank_name", "state"])

    with sqlite3.connect(DB_PATH) as conn:
        banks_table.to_sql("banks", conn, if_exists="replace", index=False)
        metrics_table.to_sql("quarterly_metrics", conn, if_exists="replace", index=False)
        conn.execute("CREATE INDEX idx_metrics_rssd_date ON quarterly_metrics(rssd_id, report_date);")
        conn.execute("CREATE INDEX idx_metrics_date_camels ON quarterly_metrics(report_date, composite_camels_z);")
        conn.execute("CREATE INDEX idx_metrics_date_hist_npl ON quarterly_metrics(report_date, z_hist_npl);")

        if not stablecoin_df.empty:
            stablecoin_df.to_sql("stablecoin_metrics", conn, if_exists="replace", index=False)
            conn.execute("CREATE INDEX idx_stable_symbol_date ON stablecoin_metrics(symbol, report_date);")

        conn.execute("VACUUM;")
        conn.execute("ANALYZE;")

    print(f"Database build complete! Saved to {DB_PATH}")
