#!/usr/bin/env python3
"""All 52 QC_05 RMS conditions, one row per condition, for Warm or Cold PASS."""

import os, re, glob, sys
from datetime import datetime
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = "/home/ke/Documents/result_hub"
EXCLUDE_BOARDS = {'G_00063'}

board_types = ['G', 'H', 'J', 'K', 'L', 'LK']
type_colors = {'G': 'tab:blue', 'H': 'tab:orange', 'J': 'tab:green',
               'K': 'tab:blue',  'L': 'tab:purple', 'LK': 'tab:red'}

# ── helpers ──────────────────────────────────────────────────────────────────

def parse_date(fname):
    m = re.search(r'_(\d{2})_(\d{2})_(\d{4})_', fname)
    if m:
        mm, dd, yyyy = m.groups()
        try: return datetime(int(yyyy), int(mm), int(dd))
        except ValueError: pass
    return datetime.min

def board_type(entry):
    m = re.match(r'^(LK|[GHJKL])_', entry)
    return m.group(1) if m else None

def latest_pass(folder, env):
    """Return latest <env> PASS csv (env = 'Warm' or 'Cold')."""
    pattern = f'_{env}_.*_PASS\\.csv(\\.csv)?$'
    files = [f for f in glob.glob(os.path.join(folder, "*.csv*"))
             if re.search(pattern, os.path.basename(f))
             and not re.search(r'_PASS_\d+\.csv$', os.path.basename(f))]
    return max(files, key=lambda f: parse_date(os.path.basename(f))) if files else None

def load_all_rms(csv_path):
    """Return sorted list of (key, cond_desc, [128 floats])."""
    rows = []
    with open(csv_path) as f:
        for line in f:
            if not line.startswith('QC_05_'):
                continue
            parts = line.strip().split(',')
            key  = parts[0]
            cond = parts[1] if len(parts) > 1 else ''
            try:
                idx = parts.index('128-Ch Distribution')
                vals = [float(v) for v in parts[idx+1:idx+129]]
                if len(vals) == 128:
                    rows.append((key, cond, vals))
            except (ValueError, IndexError):
                pass
    rows.sort(key=lambda r: r[0])
    return rows

# ── main plot function ────────────────────────────────────────────────────────

def make_plot(env):
    # collect boards
    boards = []
    for entry in sorted(os.listdir(ROOT)):
        btype = board_type(entry)
        if not btype or entry in EXCLUDE_BOARDS:
            continue
        folder = os.path.join(ROOT, entry)
        if not os.path.isdir(folder):
            continue
        csv = latest_pass(folder, env)
        if csv:
            boards.append((btype, entry, csv))

    type_order = {t: i for i, t in enumerate(board_types)}
    boards.sort(key=lambda x: (type_order[x[0]], x[1]))
    print(f"[{env}] {len(boards)} boards with PASS data:")

    # load data
    board_rows = []
    for btype, bid, csv in boards:
        print(f"  [{btype}] {bid:15s}  {os.path.basename(csv)}")
        board_rows.append(load_all_rms(csv))
    n_cond = len(board_rows[0])
    for i, rows in enumerate(board_rows):
        if len(rows) != n_cond:
            print(f"  WARNING: {boards[i][1]} has {len(rows)} conditions")

    cond_descs = [r[1] for r in board_rows[0]]

    n_boards = len(boards)
    n_ch = n_boards * 128
    board_starts = [bi * 128 for bi in range(n_boards)]
    x = np.arange(n_ch)

    # assemble data array (n_cond × n_ch)
    data = np.zeros((n_cond, n_ch))
    for ci in range(n_cond):
        for bi, rows in enumerate(board_rows):
            data[ci, bi*128:(bi+1)*128] = rows[ci][2]

    print(f"  {n_cond} conditions · {n_ch} channels")

    # ── plot ──────────────────────────────────────────────────────────────────
    FIG_W = 34
    ROW_H = 2.8
    fig, axes = plt.subplots(n_cond, 1, figsize=(FIG_W, n_cond * ROW_H),
                              sharex=True)

    from matplotlib.lines import Line2D

    for ci, ax in enumerate(axes):
        # data points coloured by board type
        for btype in board_types:
            mask = np.array([b[0] == btype for b in boards])
            if not mask.any():
                continue
            idx = np.where(np.repeat(mask, 128))[0]
            ax.plot(x[idx], data[ci, idx], '.', color=type_colors[btype],
                    markersize=2, alpha=0.75, rasterized=True)

        # y range = 2× data span, centred
        lo, hi = data[ci].min(), data[ci].max()
        center = (hi + lo) / 2
        half   = hi - lo
        ax.set_ylim(center - half, center + half)
        label_y = center + half * 0.92

        # board dividers + board labels (top of each row)
        for bi, (btype, bid, _) in enumerate(boards):
            xs = board_starts[bi]
            ax.axvline(xs, color='#cccccc', linewidth=0.3, zorder=0)
            ax.text(xs + 64, label_y, bid,
                    fontsize=5, ha='center', va='top',
                    color=type_colors[btype], rotation=60, clip_on=True)

        # condition title
        cond_label = cond_descs[ci].replace('_DAC0x10', '').replace('_', ' ')
        ax.set_title(f"#{ci+1:02d}  {cond_label}", fontsize=8, loc='left', pad=3)

        ax.yaxis.set_major_locator(plt.MaxNLocator(nbins=4))
        ax.tick_params(axis='y', labelsize=7)
        ax.set_ylabel("RMS", fontsize=7)
        ax.grid(axis='y', linewidth=0.3, alpha=0.5)
        ax.set_xlim(-10, n_ch + 10)
        ax.tick_params(axis='x', bottom=False, labelbottom=False)

    axes[-1].set_xlabel("← boards sequential left to right →", fontsize=11)

    # legend on first subplot
    legend_elements = [Line2D([0],[0], marker='o', color='w',
                              markerfacecolor=type_colors[t], markersize=7, label=f'FEMB-{t}')
                       for t in board_types if any(b[0]==t for b in boards)]
    axes[0].legend(handles=legend_elements, loc='upper right', fontsize=8,
                   framealpha=0.9, ncol=len(legend_elements))

    fig.suptitle(
        f"FEMB G/H/J/K/L/LK  {env} PASS – All {n_cond} QC_05 RMS conditions  "
        f"({n_boards} boards · {n_ch} channels)",
        fontsize=14, y=1.0)

    fig.subplots_adjust(hspace=0.45, left=0.06, right=0.995, top=0.999, bottom=0.005)

    out = os.path.join(ROOT, f"rms_{env.lower()}_pass_all_conditions.png")
    fig.savefig(out, dpi=120, bbox_inches='tight')
    print(f"  Saved: {out}")
    plt.close()

# ── run ───────────────────────────────────────────────────────────────────────

make_plot("Warm")
make_plot("Cold")
