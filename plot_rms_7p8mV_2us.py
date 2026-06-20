#!/usr/bin/env python3
"""Warm vs Cold RMS comparison for all 7.8mV/fC 2us conditions."""

import os, re, glob
from datetime import datetime
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = "/home/ke/Documents/result_hub"
EXCLUDE_BOARDS = {'L_00012', 'K_00005', 'G_00063'}

board_types = ['G', 'H', 'J', 'K', 'L']
# 可用的 tab 调色板（10 色，区分度高）：
#   tab:blue  tab:orange  tab:green  tab:red   tab:purple
#   tab:brown tab:pink    tab:gray   tab:olive tab:cyan
# 其他写法：基础单字母 b/g/r/c/m/y/k/w、CSS 颜色名(navy/crimson/teal…)、十六进制(#1f77b4)
# 注意：tab:gray 与分隔线同色易混；当前 H 与 K 同为 tab:orange 会撞色。
type_colors  = {'G': 'tab:blue', 'H': 'tab:orange', 'J': 'tab:green',
                'K': 'tab:pink',  'L': 'tab:purple'}

TARGET_KEYS = [
    'QC_05_07_Bandgap_RMS',   # SE_200mVBL_7_8mVfC_2_0us
]

# ── helpers ──────────────────────────────────────────────────────────────────

def parse_date(fname):
    m = re.search(r'_(\d{2})_(\d{2})_(\d{4})_', fname)
    if m:
        mm, dd, yyyy = m.groups()
        try: return datetime(int(yyyy), int(mm), int(dd))
        except ValueError: pass
    return datetime.min

def board_type(entry):
    m = re.match(r'^([GHJKL])_', entry)
    return m.group(1) if m else None

def latest_pass(folder, env):
    pattern = f'_{env}_.*_PASS\\.csv$'
    files = [f for f in glob.glob(os.path.join(folder, "*.csv"))
             if re.search(pattern, os.path.basename(f))
             and not re.search(r'_PASS_\d+\.csv$', os.path.basename(f))]
    return max(files, key=lambda f: parse_date(os.path.basename(f))) if files else None

def load_target_rows(csv_path, keys):
    """Return dict key -> [128 floats] for the requested keys."""
    result = {}
    with open(csv_path) as f:
        for line in f:
            parts = line.strip().split(',')
            if parts[0] not in keys:
                continue
            try:
                idx = parts.index('128-Ch Distribution')
                vals = [float(v) for v in parts[idx+1:idx+129]]
                if len(vals) == 128:
                    result[parts[0]] = (parts[1], vals)   # (cond_desc, vals)
            except (ValueError, IndexError):
                pass
    return result

# ── collect boards that have BOTH Warm and Cold PASS ─────────────────────────

all_boards = {}   # bid -> {btype, warm_csv, cold_csv}
for entry in sorted(os.listdir(ROOT)):
    btype = board_type(entry)
    if not btype or entry in EXCLUDE_BOARDS:
        continue
    folder = os.path.join(ROOT, entry)
    if not os.path.isdir(folder):
        continue
    w = latest_pass(folder, 'Warm')
    c = latest_pass(folder, 'Cold')
    if w and c:
        all_boards[entry] = dict(btype=btype, warm=w, cold=c)

type_order = {t: i for i, t in enumerate(board_types)}
boards = sorted(all_boards.items(), key=lambda x: (type_order[x[1]['btype']], x[0]))
print(f"{len(boards)} boards with both Warm and Cold PASS:")
for bid, info in boards:
    print(f"  [{info['btype']}] {bid:15s}  W: {os.path.basename(info['warm'])}")
    print(f"  {'':18s}  C: {os.path.basename(info['cold'])}")

# ── load data ─────────────────────────────────────────────────────────────────

n_boards = len(boards)
n_ch = n_boards * 128
board_starts = [i * 128 for i in range(n_boards)]
x = np.arange(n_ch)

# warm_data[key] = np.array(n_ch)
# cold_data[key] = np.array(n_ch)
warm_data, cold_data, cond_descs = {}, {}, {}

for ki, key in enumerate(TARGET_KEYS):
    warm_data[key] = np.full(n_ch, np.nan)
    cold_data[key] = np.full(n_ch, np.nan)

for bi, (bid, info) in enumerate(boards):
    sl = slice(bi*128, (bi+1)*128)
    wrows = load_target_rows(info['warm'], TARGET_KEYS)
    crows = load_target_rows(info['cold'], TARGET_KEYS)
    for key in TARGET_KEYS:
        if key in wrows:
            cond_descs[key] = wrows[key][0]
            warm_data[key][sl] = wrows[key][1]
        if key in crows:
            cold_data[key][sl] = crows[key][1]

# ── plot ──────────────────────────────────────────────────────────────────────

n_cond = len(TARGET_KEYS)
FIG_W = 34
ROW_H = FIG_W * 3 / 4 / n_cond   # 4:3 overall
fig, axes = plt.subplots(n_cond, 1, figsize=(FIG_W, n_cond * ROW_H), sharex=True)
if n_cond == 1:
    axes = [axes]

for ci, (key, ax) in enumerate(zip(TARGET_KEYS, axes)):
    wd = warm_data[key]
    cd = cold_data[key]

    for btype in board_types:
        mask = np.array([all_boards[bid]['btype'] == btype for bid, _ in boards])
        if not mask.any():
            continue
        idx = np.where(np.repeat(mask, 128))[0]
        col = type_colors[btype]
        ax.plot(x[idx], wd[idx], 'o', color=col,
                markersize=8, alpha=0.55, rasterized=True)
        ax.plot(x[idx], cd[idx], '^', color=col,
                markersize=8, markeredgewidth=1.2, alpha=0.75, rasterized=True)

    # y range = 2× combined data span
    combined = np.concatenate([wd[np.isfinite(wd)], cd[np.isfinite(cd)]])
    lo, hi = combined.min(), combined.max()
    center = (hi + lo) / 2
    half   = hi - lo
    ax.set_ylim(center - half, center + half)
    label_y = center + half * 0.95

    # board dividers + labels
    for bi, (bid, info) in enumerate(boards):
        xs = board_starts[bi]
        ax.axvline(xs, color='#cccccc', linewidth=0.5, zorder=0)
        ax.text(xs + 64, label_y, bid,
                fontsize=9, ha='center', va='top',
                color=type_colors[info['btype']], rotation=60, clip_on=True)

    cond_label = cond_descs.get(key, key).replace('_DAC0x10','').replace('_',' ')
    ax.set_title(f"#{key[6:8]}  {cond_label}", fontsize=96, loc='left', pad=6)
    ax.yaxis.set_major_locator(plt.MaxNLocator(nbins=6, integer=True))
    ax.tick_params(axis='y', labelsize=13)
    ax.set_ylabel("RMS (ADC counts)", fontsize=81)
    ax.grid(axis='y', linewidth=0.5, alpha=0.5)
    ax.set_xlim(-10, n_ch + 10)
    ax.tick_params(axis='x', bottom=False, labelbottom=False)

axes[-1].set_xlabel("← boards sequential left to right →", fontsize=81)

# legend
legend_elems = (
    [Line2D([0],[0], marker='.', color='w', markerfacecolor=type_colors[t],
             markersize=12, label=f'FEMB-{t}') for t in board_types
     if any(all_boards[bid]['btype']==t for bid,_ in boards)]
  + [Line2D([0],[0], marker='.', color='gray', markersize=12, label='Warm (·)'),
     Line2D([0],[0], marker='+', color='gray', markersize=12,
             markeredgewidth=1.5, label='Cold (+)')]
)
axes[0].legend(handles=legend_elems, loc='upper right', fontsize=13,
               framealpha=0.9, ncol=len(legend_elems))

fig.suptitle(
    f"7.8 mV/fC · 2 µs  SE 200mVBL  –  Warm (·) vs Cold (+)  "
    f"({n_boards} boards with both PASS)",
    fontsize=18, y=1.0)

fig.subplots_adjust(hspace=0.45, left=0.06, right=0.995, top=0.999, bottom=0.005)

out = os.path.join(ROOT, "rms_7p8mV_2us_warm_vs_cold.png")
fig.savefig(out, dpi=120, bbox_inches='tight')
print(f"\nSaved: {out}")
plt.close()
