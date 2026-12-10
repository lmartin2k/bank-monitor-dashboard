"""Unit tests for core banking surveillance formulas and schema-safe SQL helpers.

Run from the repository root with:
    pytest
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.config import thresholds as T


# ---------------------------------------------------------------------------
# Pure formula mirrors matching 2_build_database.py for deterministic testing
# ---------------------------------------------------------------------------
def calc_texas_ratio(
    nonaccrual: float, pd90: float, oreo: float, tangible_equity: float, acl: float
) -> float:
    denom = tangible_equity + acl
    if denom <= 0:
        return np.nan
    return (nonaccrual + pd90 + oreo) / denom


def calc_adj_tce_ratio(
    tangible_equity: float,
    afs_unrealized_gl: float,
    htm_unrealized_gl: float,
    total_assets: float,
    intangible_assets: float,
) -> float:
    tang_assets = total_assets - intangible_assets
    if tang_assets <= 0:
        return np.nan
    return (tangible_equity + afs_unrealized_gl + htm_unrealized_gl) / tang_assets


def calc_liq_to_uninsured(liquid_assets: float, uninsured_deposits: float) -> float:
    if uninsured_deposits <= 0:
        return np.nan
    return liquid_assets / uninsured_deposits


def calc_cet1_coalesce(rcfap859: float, rcfwp859: float, rcoap859: float) -> float:
    """Coalesce CET1 across Standardized, Advanced Approaches, and Domestic filers."""
    s = (
        pd.Series([rcfap859])
        .fillna(pd.Series([rcfwp859]))
        .fillna(pd.Series([rcoap859]))
        .fillna(0.0)
    )
    return float(s.iloc[0])


def calc_nim_4q_change_bps(nim_series: pd.Series) -> pd.Series:
    return (nim_series - nim_series.shift(4)) * 10000.0


def safe_col_sql_pure(
    available_cols: set[str],
    col_name: str,
    expr_if_present: str,
    fallback_sql: str = "NULL",
) -> str:
    return expr_if_present if col_name in available_cols else fallback_sql


# ---------------------------------------------------------------------------
# Test Cases
# ---------------------------------------------------------------------------
def test_texas_ratio_healthy_and_severe() -> None:
    # Healthy bank: $5M NPAs / ($90M Tang Eq + $10M ACL) = 5.0%
    assert calc_texas_ratio(3.0, 1.0, 1.0, 90.0, 10.0) == pytest.approx(0.05)

    # Distressed bank: $110M NPAs / ($80M Tang Eq + $20M ACL) = 110.0% (> 100% Severe)
    severe_val = calc_texas_ratio(80.0, 20.0, 10.0, 80.0, 20.0) * 100.0
    assert severe_val > T.TEXAS_RATIO_SEVERE

    # Zero denominator returns NaN rather than ZeroDivisionError
    assert np.isnan(calc_texas_ratio(10.0, 0.0, 0.0, 0.0, 0.0))


def test_adj_tce_captures_mark_to_market_insolvency() -> None:
    # $100M Tang Eq, -$120M unrealized bond losses on $1,000M tangible assets -> -2.0%
    adj_tce_pct = (
        calc_adj_tce_ratio(
            tangible_equity=100.0,
            afs_unrealized_gl=-40.0,
            htm_unrealized_gl=-80.0,
            total_assets=1050.0,
            intangible_assets=50.0,
        )
        * 100.0
    )
    assert adj_tce_pct == pytest.approx(-2.0)
    assert adj_tce_pct <= T.ADJ_TCE_CRITICAL


def test_liq_to_uninsured_coverage_and_zero_uninsured() -> None:
    # $400M liquid assets / $500M uninsured deposits = 80% (< 100% Watch)
    cov_pct = calc_liq_to_uninsured(400.0, 500.0) * 100.0
    assert cov_pct == pytest.approx(80.0)
    assert cov_pct < T.LIQ_TO_UNINSURED_WATCH

    # Zero uninsured deposits safely returns NaN
    assert np.isnan(calc_liq_to_uninsured(400.0, 0.0))


def test_cet1_advanced_approaches_fallback() -> None:
    # Advanced Approaches filer reports RCFWP859 while RCFAP859 is NaN
    assert calc_cet1_coalesce(np.nan, 150_000.0, np.nan) == pytest.approx(150_000.0)
    # Domestic-only filer reports RCOAP859
    assert calc_cet1_coalesce(np.nan, np.nan, 25_000.0) == pytest.approx(25_000.0)
    # All missing defaults to 0.0
    assert calc_cet1_coalesce(np.nan, np.nan, np.nan) == 0.0


def test_nim_4q_compression_bps() -> None:
    nim = pd.Series([0.0350, 0.0340, 0.0320, 0.0300, 0.0290])
    chg_bps = calc_nim_4q_change_bps(nim)
    assert pd.isna(chg_bps.iloc[0])
    # 2.90% - 3.50% = -60 bps (< -50 bps Severe threshold)
    assert chg_bps.iloc[4] == pytest.approx(-60.0)
    assert chg_bps.iloc[4] < T.NIM_4Q_CHG_SEVERE_BPS


def test_safe_col_sql_handles_missing_and_present_columns() -> None:
    cols = {"total_assets", "adj_tce_ratio"}
    assert (
        safe_col_sql_pure(cols, "adj_tce_ratio", "m.adj_tce_ratio * 100") == "m.adj_tce_ratio * 100"
    )
    assert safe_col_sql_pure(cols, "ndfi_unused_pe", "m.ndfi_unused_pe / 1000.0") == "NULL"
