"""Centralized Markdown glossaries and methodology references for all dashboard pages.

Separating long-form documentation from Streamlit UI code keeps page modules
concise, readable, and easy to maintain.
"""

from __future__ import annotations

INDUSTRY_TRENDS_GLOSSARY_MD: str = """
#### Why Segment by Asset Tier & Use Peer Medians?
Institutional bank research desks (KBW, Piper Sandler, Goldman Sachs) and the **FDIC Quarterly Banking Profile (QBP)** separate the U.S. banking system into three structural tiers because the ~35 banks above `$100B` hold over 70% of industry assets and would otherwise distort industry-wide averages:
* **Large / G-SIB (`>$100B`):** Diversified fee income, capital-markets/trading desks, international offices, and Category I–IV stress-test/AOCI rules.
* **Regional (`$10B–$100B`):** Spread-dependent commercial & CRE lenders competing directly with money-market funds for commercial deposits.
* **Community (`<$10B`):** Relationship-driven local lenders funded primarily by sticky core retail deposits; often elect the simplified CBLR capital framework.

We plot **peer medians** for ratios (eliminating distortion from single failing banks or specialty credit-card monolines) and **stacked dollar totals ($B)** for systemic risk pools so you can see where aggregate dollar risk sits.

---

#### Macro Trend Metrics & What Divergence Signals
| Category | Metrics Tracked | Analytical Signal to Watch |
| :--- | :--- | :--- |
| **Earnings & Margin Cycle** | **NIM (%)**, **Cost of Deposits (%)**, **ROA (%)**, **ROTCE (%)**, **PPNR / Assets (%)** | Comparing **NIM** and **Cost of Deposits** across tiers reveals the **deposit-beta battle**—when regional Cost of Deposits rises faster than G-SIBs, regional NIM compresses first. **PPNR / Assets** shows core earning power before CECL provisions. |
| **Credit & Concentration Cycle** | **Noncurrent / Assets (%)**, **Annualized Net Charge-Offs (%)**, **CRE / (Tier 1 + ACL) (%)** | Tracks where credit losses surface first in a downturn (e.g., consumer/credit-card NCOs often spike first at `>$100B` banks, while commercial real estate NPAs concentrate in `$10B–$100B` regionals). |
| **Funding & Deposit Franchise** | **Loans-to-Deposits (%)**, **Uninsured Deposits (%)**, **NIB Deposits (%)** | Falling **NIB (%)** (0%-cost checking accounts migrating into high-yield CDs) alongside rising **Loans-to-Deposits** signals tightening system liquidity and future margin pressure. |
| **System Risk Pools ($B)** | **Unrealized AFS+HTM G/L ($B)**, **Total NDFI Exposure ($B)**, **Brokered Deposits ($B)** | Measures aggregate dollar overhang across the banking system: rate-driven bond duration losses, shadow-bank/private-credit exposure (`PV05`–`PV16`), and wholesale funding reliance. |
"""

SCREENER_GROUP1_MD: str = """
1. **Texas Ratio (%):** `(Nonaccrual Loans + 90+ DPD + OREO) / (Tangible Equity + ACL)`. *Thresholds:* **> 50%** Watch; **> 100%** Severe failure risk (bad assets exceed the entire tangible capital and reserve cushion).
2. **Tier 1 Leverage Ratio (%):** `Tier 1 Capital / Average Total Assets` (Schedule RC-R `7204`). *PCA Statutory Thresholds:* **< 5.0%** below Well-Capitalized; **< 4.0%** Undercapitalized; **≤ 2.0%** Critically Undercapitalized (mandatory FDIC receivership within 90 days).
3. **Noncurrent Assets / Total Assets (%):** `(Nonaccrual Loans + 90+ DPD + OREO) / Total Assets`. *Thresholds:* **> 2.0%** Watch; **> 5.0%** Severe asset-quality deterioration.
4. **CRE / Cap (%):** `Total CRE Loans / (Tier 1 Capital + ACL)`. *Interagency FIL-104-2006 Guidance:* **> 300%** (especially when paired with ≥ 50% 3-year CRE growth) triggers heightened supervisory scrutiny.
5. **Unrl G/L / CET1 (%):** `(AFS Unrealized G/L + HTM Unrealized G/L) / CET1 Capital` (pre-tax; negative = paper loss). *Thresholds:* **< -25%** Watch; **< -50%** Severe capital drag; **< -100%** losses exceed CET1 buffer.
"""

SCREENER_GROUP2_MD: str = """
Developed and popularized after the 2023 regional-bank failures to capture **mark-to-market insolvency, bank-run liquidity, and margin compression** using public Call Report filings:

* **Adj. TCE (%) — *Adjusted Capital Stress Test*:** `(Tangible Equity + AFS & HTM Unrealized G/L) / Tangible Assets`. Strips out goodwill and deducts unrealized bond losses to test real mark-to-market solvency. *Thresholds:* **< 7.0%** Watch; **< 5.0%** Severe; **≤ 0.0%** Critical (mark-to-market insolvent if forced to sell securities). *Note:* For Category I/II G-SIBs, AFS losses are already reflected in equity, so this ratio is slightly conservative on AFS while capturing HTM.
* **Liq / Unins (%) — *Bank-Run Liquidity Coverage*:** `Liquid Assets (Cash + Securities) / Uninsured Deposits`. Public Call Report proxy for immediate run coverage (since unused FHLB and Fed Discount Window borrowing lines are not disclosed in public Call Reports). *Thresholds:* **< 100%** Watch (cannot cover a full uninsured run from on-balance-sheet liquidity alone); **< 50%** Severe.
* **Loans / Dep (%) — *Funding Stretch*:** `Total Loans / Total Deposits`. *Thresholds:* **> 90%** Watch; **> 100%** Severe (heavily loaned-up and reliant on wholesale/FHLB funding).
* **Uninsured (%) — *Depositor Flight Risk*:** `Uninsured Deposits / Total Deposits` (Schedule RC-O `RCON5597` for ≥ $1B; FDIC estimate for < $1B). *Thresholds:* **> 40%** Watch; **> 50%** High run risk.
* **NIM 4Q Chg (bps) — *Margin Compression Test*:** Current quarter's annualized NIM minus the same quarter one year prior, in basis points. *Thresholds:* **< -25 bps** Watch; **< -50 bps** Severe margin compression (deposit costs rising faster than asset yields, threatening organic loss-absorption capacity).
"""

SCREENER_GROUP3_MD: str = """
* **SCOR Proxy (`0–100`):** 12-factor quarterly downgrade risk index modeled on the FDIC's Statistical CAMELS Off-Site Rating (SCOR) inputs, scored within each bank's asset tier. *Thresholds:* **≥ 50.0** Watch; **≥ 75.0** High 1-year downgrade risk.
* **CAMELS Z & CAMELS N (`X/6`):** Equal-weighted peer-tier Z-score across Capital (-), NPA (+), Texas Ratio (+), ROA (-), Liquidity (-), and Uninsured Deposits (+). *Thresholds:* **> +1.50** Watch; **> +2.00** Severe. **`CAMELS N`** flags when fewer than 6 components are reported (e.g., CBLR banks without CET1).
"""

STABLECOINS_DIRECTORY_MD: str = """
#### 1. Regulated Payment Stablecoins (Public Blockchain Tokens)
* **`USDC` (USD Coin):** Issued by **Circle** (National Trust Bank Charter applicant / state money transmitter & reserve custody at **BNY Mellon** and **BlackRock**).
* **`RLUSD` (Ripple USD):** Issued by **Standard Custody & Trust Company, LLC** (New York State Limited Purpose Trust Charter regulated by **NYDFS**).
* **`USDG` (Global Dollar):** Issued by **Paxos Trust Company** (National / NYDFS-regulated Trust Company).
* **`PYUSD` (PayPal USD):** Issued by **Paxos Trust Company** on behalf of PayPal (**OCC / NYDFS** supervised trust charter).
* **`USDP` (Pax Dollar):** Issued by **Paxos Trust Company** (**OCC / NYDFS** supervised trust charter).
* **`SOFID` (SoFiUSD):** Issued by **SoFi Bank, N.A.** (Federally chartered National Bank regulated by the **OCC** and **Federal Reserve**).
* **`USDTB` (Ethena USDtb):** Issued by **Anchorage Digital Bank, N.A.** (Federally chartered National Trust Bank regulated by the **OCC**).
* **`USAT` (Tether USAT):** Issued by **Anchorage Digital Bank, N.A.** (Federally chartered National Trust Bank regulated by the **OCC**).
* **`GUSD` (Gemini Dollar):** Issued by **Gemini Trust Company, LLC** (New York State Limited Purpose Trust Charter regulated by **NYDFS**).

---

#### 2. Bank-Issued Deposit Tokens & Digital-Rail Charters
* **`EREBOR` (Erebor Bank, N.A. — Cert #59378):** Federally chartered National Bank (**OCC / FDIC**) focused on digital-asset and tokenized deposit settlement rails (sourced automatically from FFIEC Call Reports).
* **`ANCHORAGE` (Anchorage Digital Bank, N.A. — Cert #59315):** Federally chartered National Trust Bank (**OCC**).
* **`CUSTODIA` (Custodia Bank — Cert #59337):** Wyoming Special Purpose Depository Institution (**SPDI**).
* **`CUBI-CBIT` (Customers Bank — Cert #34444):** State Member Bank (**Federal Reserve / PA**) operating the CBIT tokenized instant payment network.
* **`JPMD` (JPM Coin / Kinexys Digital Payments):** Issued by **JPMorgan Chase Bank, N.A.** (**OCC / Federal Reserve**) on permissioned institutional ledgers (ingested via `deposit_tokens_manual.csv` when disclosed).
"""

BROKERED_DEPOSITS_GLOSSARY_MD: str = """
Use this reference to interpret how each Call Report data element distinguishes **Funding Demand**
*(banks needing wholesale or brokered funding)* from **Excess Liquidity / Active Placers**
*(deposit-rich banks active in reciprocal or brokered networks)*.

| Data Element | Definition & Call Report Source | Funding Demand Signal *(Needs Deposits)* | Excess Liquidity Signal *(Surplus / Active Placer)* |
| :--- | :--- | :--- | :--- |
| **Assets ($M) & Deposits ($M)** | Total consolidated balance sheet assets (`RCFD2170`/`RCON2170`) and total domestic + foreign deposits (`RCON2200` + `RCFN2200`). | Establishes ticket size and funding scale; rapid deposit shrinkage signals urgent replacement needs. | Identifies large deposit pools capable of deploying meaningful surplus liquidity into networks. |
| **Loans / Dep (%)** | `Total Loans / Total Deposits`. Measures how heavily the loan book consumes core deposit funding. | **High (≥ 85%–100%+):** "Loaned-up" balance sheet; bank must raise brokered or wholesale funds to support lending. | **Low (≤ 70%):** Structural deposit surplus; bank has excess funding capacity beyond its local loan demand. |
| **Liquid / Assets (%)** | `(Cash + Due From Banks + Securities) / Total Assets`. Measures on-balance-sheet liquidity cushion. | **Low (≤ 12%–15%):** Thin liquidity buffer; bank has little room to absorb outflows without raising brokered CDs. | **High (≥ 20%+):** Ample cash and marketable securities confirming genuine excess liquidity. |
| **Brokered ($M) & Brokered / Dep (%)** | Total brokered deposits (`RCON2365`, Schedule RC-E Memo 1.b) and share of total deposits. | **High (≥ 10%–15%+):** Active reliance on third-party wholesale funding to bridge deposit gaps. | **> $0 alongside low L/D:** Confirms the bank has operational onboarding and active brokered/network rails in place. |
| **Brok. Mat ≤1Y ($M)** | Brokered deposits with remaining maturity of 1 year or less (Schedule RC-E Memo 1.d.(1) `RCONHK06` + 1.d.(3) `RCONK220`). | **High:** Near-term **rollover wall**; bank must continuously refinance maturing brokered CDs or replace them. | *Secondary:* Less relevant for surplus banks unless evaluating short-term sweep turnover. |
| **Total Reciprocal ($M) & Reciprocal / Dep (%)** | All deposits received via reciprocal placement networks like IntraFi ICS/CDARS (`RCONJH83`, Schedule RC-E Memo 1.g). | **High alongside high L/D:** Bank is using reciprocal networks defensively to retain large uninsured depositors. | **High alongside low L/D:** Strongest indicator of an active network participant managing large-balance deposit flows. |
| **Brokered Recip ($M)** | Reciprocal deposits that fail the statutory safe harbor and count as brokered (`RCONG803`, Schedule RC-O Item 9). | **> $0:** Indicates the bank breached its reciprocal cap or lost safe-harbor status (e.g., PCA or CAMELS downgrade). *(Note: Starting Q3 2026, FFIEC made public RC-O Item 9 data confidential to protect nonpublic ratings.)* | **= $0:** Confirms the bank operates cleanly within its statutory safe-harbor cap as a well-rated agent institution. |
| **FHLB / Assets (%)** | Federal Home Loan Bank advances (Schedule RC-M Item 5.a) as a share of total assets. | **High (≥ 15%–20%):** Heavy reliance on collateralized wholesale borrowing; bank is likely hunting for alternative deposit funding. | **Low (≤ 5%):** Confirms the bank is organically deposit-funded and not reliant on borrowed liquidity. |
| **Cost of Dep (%)** | Annualized deposit interest expense divided by total deposits (Schedule RI Item 2.a). | **Elevated vs. peers:** Bank is paying up defensively to attract or retain rate-sensitive funding. | **Low to moderate:** Signals a sticky, low-cost deposit franchise with room to earn a spread deploying excess funds. |
| **Tier 1 Lev (%)** | `Tier 1 Capital / Average Total Assets` (Prompt Corrective Action statutory leverage ratio). | **Near or < 5.0%:** Approaching the Well-Capitalized floor; dropping below 5.0% triggers FDIC Section 29 restrictions on accepting or rolling over brokered deposits. | **≥ 5.0% (Required):** Confirms Well-Capitalized status, ensuring full eligibility for reciprocal safe harbors and unobstructed network participation. |
"""

INTERNATIONAL_GLOSSARY_MD: str = """
FFIEC Call Reports do not directly report raw SWIFT or Fedwire cross-border payment volumes. This view triangulates four complementary Call Report pillars to identify both global clearing hubs and niche regional trade-finance specialists:

| Pillar | Call Report Source & MDRM Codes | What It Measures |
| :--- | :--- | :--- |
| **1. Trade Finance & Guarantees** | Schedule RC-L Items 2, 3, 4 (`3411` Commercial LCs, `3819` Financial Standby LCs, `3821` Performance Standby LCs) | Documentary letters of credit backing physical import/export shipments plus cross-border commercial and financial guarantees. |
| **2. Cross-Border Corporate & Sovereign Lending** | Schedule RC-C Part I Items 4.b & 7 (`1764` Non-U.S. C&I Loans, `2081` Foreign Government & Official Institution Loans) | Direct working-capital, trade-finance, and sovereign lending to non-U.S. companies, governments, and multilateral organizations. |
| **3. Correspondent Banking & Foreign Offices** | Schedule RC (`RCFN2200` Foreign Office Deposits), Schedule RC-A (`0070` Due From Foreign Banks / **Nostro**), Schedule RC-E (`2213`/`2236`/`2216`/`2377` Foreign Bank & Govt Deposits / **Vostro**) | Captures USD correspondent clearing rails (Vostro accounts held by foreign banks at U.S. banks to clear USD wires) and offshore branch footprints. |
| **4. Retail Cross-Border Remittances** | Schedule RC-M Item 16 (`RCONN523` Count, `RCONN524` Dollar Value — reported annually in Q4 and carried forward up to 3 quarters) | Outbound consumer remittance transfers sent to individuals abroad; dollar value is required for institutions processing >500 transfers/year. |
"""
