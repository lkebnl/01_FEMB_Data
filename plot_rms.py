#!/usr/bin/env python3
"""Plot RMS per channel for FEMB G H J K L warm PASS boards."""

import os
import re
import glob
from datetime import datetime
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = "/home/ke/Documents/result_hub"

# QC_05_01: SE_200mVBL_4_7mVfC_0_5us (default view)
TARGET_ROW = "QC_05_01_Bandgap_RMS"

def parse_date_from_filename(fname):
    """Extract date from filename like ..._Warm_MM_DD_YYYY_PASS.csv"""
    m = re.search(r'_(\d{2})_(\d{2})_(\d{4})_', fname)
    if m:
        mm, dd, yyyy = m.groups()
        try:
            return datetime(int(yyyy), int(mm), int(dd))
        except ValueError:
            return datetime.min
    return datetime.min

def get_board_type(folder_name):
    """Extract board type letter from folder name like G_00005 -> G"""
    m = re.match(r'^([GHJKL])_', folder_name)
    return m.group(1) if m else None

def extract_rms_128ch(csv_path, row_key=TARGET_ROW):
    """Return 128-channel RMS list from the given CSV file."""
    with open(csv_path, 'r') as f:
        for line in f:
            if line.startswith(row_key + ','):
                parts = line.strip().split(',')
                # Find '128-Ch Distribution' marker
                try:
                    idx = parts.index('128-Ch Distribution')
                    vals = [float(x) for x in parts[idx+1:idx+129]]
                    if len(vals) == 128:
                        return vals
                except (ValueError, IndexError):
                    pass
    return None

def find_latest_warm_pass(folder_path):
    """Return path to latest Warm PASS CSV in folder."""
    candidates = glob.glob(os.path.join(folder_path, "*.csv"))
    warm_pass = [
        f for f in candidates
        if re.search(r'_Warm_.*_PASS\.csv$', os.path.basename(f))
        and not re.search(r'_PASS_\d+\.csv$', os.path.basename(f))  # skip duplicates like PASS_22
    ]
    if not warm_pass:
        return None
    return max(warm_pass, key=lambda f: parse_date_from_filename(os.path.basename(f)))

# --- Collect boards ---
board_types = ['G', 'H', 'J', 'K', 'L']
type_colors = {'G': 'tab:blue', 'H': 'tab:orange', 'J': 'tab:green',
               'K': 'tab:red', 'L': 'tab:purple'}

boards = []  # list of (board_type, board_id, folder, csv_path)
for entry in sorted(os.listdir(ROOT)):
    btype = get_board_type(entry)
    if btype is None:
        continue
    folder = os.path.join(ROOT, entry)
    if not os.path.isdir(folder):
        continue
    csv_path = find_latest_warm_pass(folder)
    if csv_path:
        boards.append((btype, entry, folder, csv_path))

# Sort: G first, then H, J, K, L; within type sort by board ID
type_order = {t: i for i, t in enumerate(board_types)}
boards.sort(key=lambda x: (type_order.get(x[0], 99), x[1]))

print(f"Found {len(boards)} boards with Warm PASS data:")
for btype, bid, _, csv in boards:
    print(f"  [{btype}] {bid:12s}  {os.path.basename(csv)}")

# --- Extract RMS ---
all_rms = []
all_labels = []
board_boundaries = []   # (x_start, board_label, color)
x_offset = 0

for btype, bid, _, csv_path in boards:
    rms = extract_rms_128ch(csv_path)
    if rms is None:
        print(f"  WARNING: no {TARGET_ROW} found in {csv_path}")
        continue
    board_boundaries.append((x_offset, bid, type_colors[btype]))
    all_rms.extend(rms)
    all_labels.extend([f"{bid}_ch{i}" for i in range(128)])
    x_offset += 128

x = np.arange(len(all_rms))

# --- Plot ---
fig, ax = plt.subplots(figsize=(32, 7))

# Draw per-board coloured dot segments
for x_start, bid, color in board_boundaries:
    seg_x = x[x_start:x_start + 128]
    seg_y = all_rms[x_start:x_start + 128]
    ax.plot(seg_x, seg_y, '.', color=color, markersize=2.5, alpha=0.75)

# Board dividers
for x_start, bid, color in board_boundaries:
    ax.axvline(x_start, color='gray', linewidth=0.4, linestyle='--', alpha=0.4)

# Board labels above plot (axes-fraction y, data x)
ymax = max(all_rms)
ymin = min(all_rms)
yrange = ymax - ymin
label_y = ymax + yrange * 0.08
for x_start, bid, color in board_boundaries:
    ax.text(x_start + 64, label_y, bid,
            fontsize=5.5, ha='center', va='bottom', color=color,
            rotation=70, clip_on=False)

# Legend per board type
from matplotlib.lines import Line2D
legend_elements = [Line2D([0], [0], marker='o', color='w',
                          markerfacecolor=type_colors[t], markersize=7, label=f'FEMB-{t}')
                   for t in board_types if any(b[0] == t for b in boards)]
ax.legend(handles=legend_elements, loc='upper right', fontsize=9, framealpha=0.8)

ax.set_xlabel("Channel index (128 per board, boards sequential left→right)", fontsize=11)
ax.set_ylabel("RMS (ADC counts)", fontsize=11)
ax.set_title(
    f"FEMB G/H/J/K/L  Warm PASS  –  {TARGET_ROW}  (SE 200 mVBL · 4.7 mV/fC · 0.5 µs)\n"
    f"{len(board_boundaries)} boards · {len(all_rms)} channels total",
    fontsize=12, pad=10)

ax.set_xlim(-10, len(all_rms) + 10)
ax.set_ylim(ymin - yrange * 0.05, ymax + yrange * 0.28)
ax.grid(axis='y', linewidth=0.4, alpha=0.4)
ax.grid(axis='x', linewidth=0.0)

# X ticks at board centres
tick_positions = [x_start + 64 for x_start, _, _ in board_boundaries]
tick_labels = [bid for _, bid, _ in board_boundaries]
ax.set_xticks(tick_positions)
ax.set_xticklabels(tick_labels, rotation=70, fontsize=5.5, ha='right')

fig.subplots_adjust(top=0.85, bottom=0.15, left=0.05, right=0.98)
out = os.path.join(ROOT, "rms_warm_pass_all_boards.png")
plt.savefig(out, dpi=150)
print(f"\nSaved: {out}")
plt.close()
