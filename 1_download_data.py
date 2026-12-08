#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Dec  2 13:28:45 2026

@author: lawre
"""
import os
from pathlib import Path
import time
import zipfile
from ffiec_data_collector import FFIECDownloader, FileFormat, Product

# 1. Create a local folder for raw downloads (ignored by GitHub)
RAW_DIR = Path("raw_data")
RAW_DIR.mkdir(parents=True, exist_ok=True)

# 2. Pass download_dir when initializing FFIECDownloader (not inside .download)
downloader = FFIECDownloader(download_dir=RAW_DIR)

# 3. Check available quarters on FFIEC
info = downloader.get_bulk_data_sources_cdr()
available = info.get("available_quarters", [])
print("Latest available quarters:", available[:8])

# 4. Pull the 16 most recent quarters (4 years) for 12Q rolling Z-scores
quarters_to_pull = (
    available[:16]
    if available
    else [
        "20260930",
        "20260630",
        "20260331",
        "20251231",
        "20250930",
        "20250630",
        "20250331",
        "20241231",
        "20240930",
        "20240630",
        "20240331",
        "20231231",
        "20230930",
        "20230630",
        "20230331",
        "20221231",
    ]
)

for q in quarters_to_pull:
  extract_path = RAW_DIR / q
  if extract_path.exists() and any(extract_path.iterdir()):
    print(f"Skipping {q} (already extracted)")
    continue

  print(f"Downloading {q} in TSV format...")
  result = downloader.download(
      product=Product.CALL_SINGLE,
      period=q,
      format=FileFormat.TSV,
      save_to_disk=True,
  )

  if result.success:
    zip_path = (
        Path(result.file_path)
        if getattr(result, "file_path", None)
        else (RAW_DIR / result.filename)
    )
    print(f"Saved: {zip_path}")
    extract_path.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
      zf.extractall(extract_path)
  else:
    print(f"Failed for {q}: {getattr(result, 'error_message', result)}")

  time.sleep(3)


# ============================================================
# PHASE 1B: DOWNLOAD BHC (FR Y-9C), NIC ATTRIBUTES & CROSSWALKS
# ============================================================
import io
from urllib.parse import urljoin
import pandas as pd
import requests

BHC_DIR = RAW_DIR / "bhc_data"
BHC_DIR.mkdir(parents=True, exist_ok=True)

HEADERS_DL = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        " (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,application/zip,*/*;q=0.8"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": (
        "https://"
        + "www.ffiec.gov"
        + "/npw/FinancialReport/FinancialDataDownload"
    ),
}

session = requests.Session()
session.headers.update(HEADERS_DL)

FFIEC_HOST = "https://" + "www.ffiec.gov"
FFIEC_ENDPOINT = urljoin(
    FFIEC_HOST, "/npw/FinancialReport/ReturnFinancialReportZipFiles"
)

# 1. FFIEC NIC Bulk CSVs (Active & Closed Attributes -> LEI, Address, Entity Type)
for zip_name in ["CSV_ATTRIBUTES_ACTIVE.zip", "CSV_ATTRIBUTES_CLOSED.zip"]:
  dest = BHC_DIR / zip_name
  if not dest.exists():
    print(f"Downloading {zip_name}...")
    try:
      r = session.get(
          FFIEC_ENDPOINT,
          params={"zipfilename": zip_name},
          headers=HEADERS_DL,
          timeout=60,
      )
      if r.status_code == 200 and zipfile.is_zipfile(io.BytesIO(r.content)):
        dest.write_bytes(r.content)
        with zipfile.ZipFile(dest, "r") as zf:
          zf.extractall(BHC_DIR)
        print(f"  Extracted {zip_name}")
    except Exception as e:
      print(f"  Warning downloading {zip_name}: {e}")

# 2. Quarterly FR Y-9C Consolidated Holding Company Files (BHCFYYYYMMDD.ZIP)
for q in quarters_to_pull:
  bhc_q_dir = BHC_DIR / q
  if bhc_q_dir.exists() and any(bhc_q_dir.iterdir()):
    continue
  zip_name = f"BHCF{q}.ZIP"
  print(f"Downloading FR Y-9C {zip_name}...")
  try:
    r = session.get(
        FFIEC_ENDPOINT,
        params={"zipfilename": zip_name},
        headers=HEADERS_DL,
        timeout=60,
    )
    if r.status_code == 200 and zipfile.is_zipfile(io.BytesIO(r.content)):
      bhc_q_dir.mkdir(parents=True, exist_ok=True)
      with zipfile.ZipFile(io.BytesIO(r.content), "r") as zf:
        zf.extractall(bhc_q_dir)
      print(f"  Extracted {zip_name}")
    else:
      print(
          f"  {zip_name} not available yet (HTTP {r.status_code}) — skipping."
      )
  except Exception as e:
    print(f"  Warning downloading {zip_name}: {e}")
  time.sleep(4)

# 3. NY Fed CRSP-FRB Link (PERMCO <-> RSSD ID)
nyfed_path = BHC_DIR / "crsp_frb_link.csv"
if not nyfed_path.exists():
  print("Downloading NY Fed CRSP-FRB Link (PERMCO crosswalk)...")
  nyfed_url = urljoin(
      "https://" + "www.newyorkfed.org",
      "/medialibrary/media/research/banking_research/data/crsp_20240930.csv",
  )
  try:
    r = session.get(nyfed_url, headers=HEADERS_DL, timeout=30)
    if r.status_code == 200 and len(r.content) > 1000:
      nyfed_path.write_bytes(r.content)
      print("  Saved crsp_frb_link.csv")
  except Exception as e:
    print(f"  Warning downloading NY Fed link: {e}")

# 4. SEC EDGAR Ticker & CIK Directory
sec_path = BHC_DIR / "sec_company_tickers.json"
if not sec_path.exists():
  print("Downloading SEC EDGAR Ticker & CIK directory...")
  sec_url = urljoin("https://" + "www.sec.gov", "/files/company_tickers.json")
  try:
    r = requests.get(
        sec_url,
        headers={"User-Agent": "ShortLineAdvisors info@shortlineadvisors.com"},
        timeout=30,
    )
    if r.status_code == 200 and len(r.content) > 1000:
      sec_path.write_bytes(r.content)
      print("  Saved sec_company_tickers.json")
  except Exception as e:
    print(f"  Warning downloading SEC directory: {e}")

print("Phase 1B holding-company & crosswalk downloads complete.")

