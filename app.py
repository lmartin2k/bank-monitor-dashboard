"""Short Line Advisors — Bank Surveillance & Modern Payment Rail Intelligence.

Thin Streamlit entrypoint configuring page metadata, injecting the brand theme,
and routing between two workspaces via ``st.navigation()``:
  1. Industry & Market Monitors (Macro / Cross-Sectional Screening)
  2. Institution Dossier (Entity-Level Bank & Holding Company Surveillance)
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
        "Industry & Market Monitors": [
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
