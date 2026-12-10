"""Short Line Advisors — Bank Surveillance & Modern Payment Rail Intelligence.

Thin Streamlit entrypoint configuring page metadata, injecting the brand theme,
and routing across three workspaces via ``st.navigation()``:
  1. Bank Subsidiary Monitors (FFIEC Call Reports 031 / 041)
  2. Holding Company Monitors (FR Y-9C / FR Y-9LP)
  3. Institution Dossier (Unified Parent BHC & Bank Subsidiary 12Q)
"""

from __future__ import annotations

import streamlit as st

from src.data.db import get_available_quarters
from src.ui.theme import (
    get_logo_and_favicon,
    inject_custom_css,
    render_footer,
    render_header,
)

logo_path, page_icon, is_horizontal = get_logo_and_favicon()

st.set_page_config(
    page_title="Short Line Advisors | Bank & Digital Rail Monitor",
    page_icon=page_icon,
    layout="wide",
)

inject_custom_css()
render_header(logo_path, is_horizontal=is_horizontal)

if not get_available_quarters():
    st.error(
        "No data found in `call_reports.db`. "
        "Run `1_download_data.py` and `2_build_database.py` first."
    )
    st.stop()

pg = st.navigation(
    {
        "Bank Subsidiary Monitors": [
            st.Page(
                "pages/1_industry_pulse.py",
                title="Industry & Peer-Tier Pulse",
                icon="📊",
                default=True,
            ),
            st.Page(
                "pages/2_troubled_screener.py",
                title="Troubled-Bank Screener",
                icon="🚨",
            ),
            st.Page(
                "pages/4_stablecoins.py",
                title="Stablecoins & Deposit Tokens",
                icon="🪙",
            ),
            st.Page(
                "pages/5_brokered_deposits.py",
                title="Brokered Deposit Market",
                icon="🎯",
            ),
            st.Page(
                "pages/6_international.py",
                title="International & Trade Finance",
                icon="🌍",
            ),
        ],
        "Holding Company Monitors": [
            st.Page(
                "pages/7_bhc_pulse.py",
                title="BHC Industry & Peer Pulse",
                icon="🏛️",
            ),
            st.Page(
                "pages/8_bhc_screener.py",
                title="BHC Supervisory Screener",
                icon="🛡️",
            ),
        ],
        "Institution Dossier": [
            st.Page(
                "pages/3_entity_dossier.py",
                title="Bank & BHC 12Q Dossier",
                icon="🏦",
            ),
        ],
    }
)

pg.run()
render_footer()
