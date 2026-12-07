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



