# Short Line Advisors | Bank Surveillance & Modern Payment Rail Monitor

An institutional-grade bank surveillance and payment-rail analytics dashboard built with **Streamlit**, **SQLite**, and **Plotly** on top of **FFIEC Call Reports (031/041)**, **FR Y-9C** holding company filings, and public digital-dollar disclosures.

Designed with a **two-zone workspace architecture** (`st.navigation`) that separates macro industry surveillance from entity-level 12-quarter CAMELS trajectories, enabling analysts to move seamlessly from sector-wide peer divergence to individual bank diagnostics.

---

## Architecture & Workspace Layout

### Zone 1: Industry & Market Monitors *(Macro & Cross-Sectional Screening)*
* **📊 Industry & Peer-Tier Pulse (`pages/1_industry_pulse.py`):** Tracks 12-quarter peer-median divergence across **Large / G-SIB (`>$100B`)**, **Regional (`$10B–$100B`)**, and **Community (`<$10B`)** tiers alongside stacked system-wide risk pools (Unrealized AFS+HTM G/L, NDFI Exposure, Brokered Deposits).
* **🚨 Troubled-Bank Screener (`pages/2_troubled_screener.py`):** Hierarchical grouped-header screener combining the **5 Core Regulatory Indicators** (Texas Ratio, Tier 1 Leverage, Noncurrent/Assets, CRE/Capital, Unrealized G/L vs. CET1), **Private-Analyst Stress Proxies** (Adjusted TCE, Liquidity/Uninsured Coverage, Loans/Deposits, 4Q NIM Compression), and **Composite Distress Scores** (FDIC SCOR Proxy, Peer-Tier CAMELS Z-Score).
* **🪙 Stablecoins & Deposit Tokens (`pages/4_stablecoins.py`):** Tracks regulated USD payment stablecoins and bank-issued deposit tokens / digital-rail charters.
* **🎯 Brokered Deposit Market (`pages/5_brokered_deposits.py`):** Dual-perspective screener switching between **Funding Demand** *(loaned-up banks facing rollover walls)* and **Excess Liquidity** *(well-capitalized surplus banks active in reciprocal/brokered networks)*.
* **🌍 International & Trade Finance (`pages/6_international.py`):** Triangulates Trade LCs, Non-U.S. C&I/Sovereign Lending, Correspondent Nostro/Vostro accounts, and annual remittances with asset-tier bubble charts and 12-quarter drilldowns.

### Zone 2: Institution Dossier *(Entity-Level Surveillance)*
* **🏦 Bank & BHC 12Q Dossier (`pages/3_entity_dossier.py`):** 6-subtab single-institution surveillance suite covering the 5-Gate Scorecard and all CAMELS pillars (`C`, `A`, `E`, `L`, `S`), complete with toggleable *"What This Unlocks"* analytical captions and parent holding company metadata.

---

## Repository Structure

```text
bank-monitor-dashboard/
├── app.py                          # Thin st.navigation() entrypoint & theme bootstrap
├── 1_download_data.py              # FFIEC Call Report & BHC bulk data downloader
├── 2_build_database.py             # ETL pipeline: MDRM extraction, ratios, SQLite build
├── requirements.txt                # Minimal production dependencies
├── pyproject.toml                  # Ruff (lint/format) & pytest configuration
├── .gitignore                      # Excludes raw_data/, caches, and local environments
│
├── src/
│   ├── config/
│   │   ├── thresholds.py           # Single source of truth for regulatory & analyst tripwires
│   │   ├── chart_notes.py          # "What This Unlocks" captions for Entity Dossier charts
│   │   └── glossaries.py           # Centralized Markdown glossaries & MDRM references
│   ├── data/
│   │   └── db.py                   # Read-only SQLite URI connector, caching, safe_col_sql
│   └── ui/
│       ├── theme.py                # Brand palette, custom CSS, inline SVG icons, chrome
│       └── charts.py               # Reusable Plotly theme, plot_box(), plot_multi_box()
│
├── pages/                          # Focused, single-responsibility Streamlit views
│   ├── 1_industry_pulse.py
│   ├── 2_troubled_screener.py
│   ├── 3_entity_dossier.py
│   ├── 4_stablecoins.py
│   ├── 5_brokered_deposits.py
│   └── 6_international.py
│
├── tests/
│   └── test_metrics.py             # Pytest suite for financial ratios & edge cases
│
└── assets/                         # Brand logos (logo.svg, favicon.png) & diagrams
```

---

## Quick Start

```bash
# 1. Clone and install dependencies
git clone https://github.com/<your-username>/bank-monitor-dashboard.git
cd bank-monitor-dashboard
pip install -r requirements.txt

# 2. Download FFIEC Call Report data & build SQLite database (skip if call_reports.db is present)
python 1_download_data.py
python 2_build_database.py

# 3. Launch the dashboard
streamlit run app.py
```

### Running Tests & Linting

```bash
pytest
ruff check .
ruff format --check .
```

---

## Key Engineering Decisions

* **Read-Only SQLite URI Mode & Bounded Caching (`src/data/db.py`):** Queries open `call_reports.db` via `mode=ro` to prevent write locks across concurrent sessions, and `@st.cache_data(ttl=3600, max_entries=25)` caps memory usage to stay comfortably within Streamlit Community Cloud free-tier RAM limits.
* **Schema-Safe SQL (`safe_col_sql`):** Optional or recently introduced FFIEC schedules (such as Q4 2024 disaggregated NDFI commitments `PV12`–`PV16`) are guarded at query time so the UI degrades gracefully against older database snapshots.
* **Single Source of Truth for Thresholds (`src/config/thresholds.py`):** All PCA, Basel III, FIL-104-2006, and private-analyst cutoffs are defined once and imported by both `pandas.Styler` cell formatters and Plotly `add_hline()` reference lines.
* **Peer-Tier Medians Over Industry Averages:** Macro trend charts group institutions into `>$100B`, `$10B–$100B`, and `<$10B` tiers and plot medians so mega-banks and specialty monolines do not distort regional or community bank trends.

---

## Data Sources
* **FFIEC Central Data Repository (CDR):** Consolidated Reports of Condition and Income (Call Reports, Schedules RC, RC-A, RC-B, RC-C, RC-E, RC-L, RC-M, RC-N, RC-O, RC-R, RI).
* **Federal Reserve NIC / FR Y-9C:** Holding company attributes, parent-subsidiary links, and consolidated BHC financials.
* **DefiLlama & Public Regulatory Disclosures:** Regulated USD payment stablecoin supply and bank-issued deposit token metrics.
