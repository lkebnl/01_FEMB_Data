#!/usr/bin/env python3
"""
Scan FEMB QC Report folders, collect CSV files, and copy them with
descriptive names: {FEMB_ID}_{Environment}_{Date}_{PASS|FAIL}.csv
"""

import os
import re
import shutil

REPORT_ROOT = "/cifs/rtss.phy.bnl.gov/femb/FEMB_QC/Report"
OUTPUT_DIR  = "/home/dune/Documents/result_hub"


def parse_final_report(md_path):
    """Return 'PASS' or 'FAIL' from the header line of a Final Report .md file."""
    try:
        with open(md_path, "r", errors="replace") as f:
            # Header may be preceded by blank lines; scan first 10 lines
            for _ in range(10):
                line = f.readline()
                if not line:
                    break
                # Header looks like:
                #   # <span style="color: green;"> FEMB # ...   PASS   Quality Control</span>
                #   # <span style="color: red;">   FEMB # ...   fail   the Quality Control...</span>
                if line.startswith("#"):
                    if re.search(r'\bPASS\b', line, re.IGNORECASE):
                        return "PASS"
                    if re.search(r'\bFAIL\b', line, re.IGNORECASE):
                        return "FAIL"
    except OSError:
        pass
    return "UNKNOWN"


def parse_csv_header(csv_path):
    """Return (date_str, environment) from the CSV header rows."""
    date_str = "unknown_date"
    environment = "unknown_env"
    try:
        with open(csv_path, "r", errors="replace") as f:
            for _ in range(20):           # header is within first 20 lines
                line = f.readline()
                if not line:
                    break
                line = line.strip()
                if line.startswith("CTS_Time,"):
                    # e.g. CTS_Time,05_01_2026_16_32_53  → keep date part MM_DD_YYYY
                    parts = line.split(",", 1)
                    if len(parts) == 2:
                        tokens = parts[1].strip().split("_")
                        # format: MM_DD_YYYY_HH_MM_SS  →  keep first 3 tokens
                        if len(tokens) >= 3:
                            date_str = "_".join(tokens[:3])
                elif line.startswith("Environment,"):
                    parts = line.split(",", 1)
                    if len(parts) == 2:
                        environment = parts[1].strip()
    except OSError:
        pass
    return date_str, environment


def find_femb_subfolders(session_path):
    """
    Return list of FEMB subfolders found inside a QC session directory.
    Handles two layouts:
      New (2026+):  session/  →  FEMBXXX_S0/  FEMBXXX_S1/
      Old (2025):   session/Report/  →  FEMBXXX_S0/  FEMBXXX_S1/
    """
    subfolders = []
    for name in os.listdir(session_path):
        full = os.path.join(session_path, name)
        if os.path.isdir(full) and name.startswith("FEMB"):
            subfolders.append(full)
    if not subfolders:
        # Try legacy Report/ subdirectory
        report_subdir = os.path.join(session_path, "Report")
        if os.path.isdir(report_subdir):
            for name in os.listdir(report_subdir):
                full = os.path.join(report_subdir, name)
                if os.path.isdir(full) and name.startswith("FEMB"):
                    subfolders.append(full)
    return subfolders


def collect_csvs():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    copied = 0
    skipped = 0
    conflicts = 0

    for month_dir in sorted(os.listdir(REPORT_ROOT)):
        month_path = os.path.join(REPORT_ROOT, month_dir)
        if not os.path.isdir(month_path) or not month_dir.startswith("Time_"):
            continue

        for session_dir in sorted(os.listdir(month_path)):
            session_path = os.path.join(month_path, session_dir)
            if not os.path.isdir(session_path):
                continue
            # Only process QC sessions, not CHK
            if not session_dir.endswith("_QC"):
                continue

            femb_dirs = find_femb_subfolders(session_path)
            if not femb_dirs:
                print(f"  [WARN] No FEMB subfolders found: {session_path}")
                continue

            for femb_dir in femb_dirs:
                # Find the CSV file (report_FEMB_X_slotY.csv)
                csv_files = [
                    f for f in os.listdir(femb_dir)
                    if f.startswith("report_FEMB_") and f.endswith("_slot0.csv")
                    or f.startswith("report_FEMB_") and re.match(r"report_FEMB_\d+_slot\d+\.csv", f)
                ]
                # Fallback: any .csv in the folder
                if not csv_files:
                    csv_files = [f for f in os.listdir(femb_dir) if f.endswith(".csv")]

                if not csv_files:
                    print(f"  [WARN] No CSV in {femb_dir}")
                    skipped += 1
                    continue

                csv_file = csv_files[0]
                csv_path = os.path.join(femb_dir, csv_file)

                # Find the Final Report
                md_files = [
                    f for f in os.listdir(femb_dir)
                    if f.startswith("Final_Report_") and f.endswith(".md")
                ]
                if not md_files:
                    print(f"  [WARN] No Final Report in {femb_dir}")
                    result = "UNKNOWN"
                else:
                    result = parse_final_report(os.path.join(femb_dir, md_files[0]))

                # Extract FEMB ID from the folder name
                # Folder: FEMBBNL_FEMB_IO-1865-1L_00016_S0  →  BNL_FEMB_IO-1865-1L_00016
                femb_folder_name = os.path.basename(femb_dir)
                # Strip leading "FEMB" prefix and trailing slot "_SX"
                femb_id_raw = re.sub(r'^FEMB', '', femb_folder_name)
                femb_id_raw = re.sub(r'_S\d+$', '', femb_id_raw)

                date_str, environment = parse_csv_header(csv_path)

                # Sanitise components for filename
                def safe(s):
                    return re.sub(r'[^\w\-]', '_', s)

                out_name = f"{safe(femb_id_raw)}_{safe(environment)}_{safe(date_str)}_{result}.csv"
                out_path = os.path.join(OUTPUT_DIR, out_name)

                if os.path.exists(out_path):
                    # Append session timestamp to avoid collision
                    ts = session_dir.split("_")[0]  # day token
                    base, ext = os.path.splitext(out_name)
                    out_name = f"{base}_{ts}{ext}"
                    out_path = os.path.join(OUTPUT_DIR, out_name)
                    conflicts += 1

                shutil.copy2(csv_path, out_path)
                print(f"  [OK] {out_name}")
                copied += 1

    print(f"\nDone. Copied: {copied}  Skipped: {skipped}  Conflicts resolved: {conflicts}")
    print(f"Output directory: {OUTPUT_DIR}")


if __name__ == "__main__":
    collect_csvs()
