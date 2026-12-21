#!/usr/bin/env python3
"""Render visual verification sheet for all 15 standalone 7-pad horizontal probe-bar TEG GDS files
(3 CAL standards: Open/Short, ShortA/OpenB, Thru + no_guard + with_guard_open + with_guard_closed)."""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from plot_teg import draw_gds_cell


def main():
    teg_dir = os.path.join(SCRIPT_DIR, "teg_7pad")
    with open(os.path.join(teg_dir, "teg_7pad_manifest.json")) as f:
        mf = json.load(f)

    # 5 rows x 3 cols:
    #   Row 0: [CAL_OPEN_SHORT] | [CAL_SHORTA_OPENB] | [CAL_THRU]
    #   Row 1..4: [no_guard] | [with_guard_open (recommended)] | [with_guard_closed]
    fig, axes = plt.subplots(5, 3, figsize=(21, 22), dpi=140)

    cals = mf.get("calibrations", [mf["calibration"]])
    for col, cal in enumerate(cals[:3]):
        ax = axes[0, col]
        x0, y0, x1, y1 = draw_gds_cell(ax, cal["gds_path"], show_blk=True)
        ax.set_xlim(x0 - 15, x1 + 15)
        ax.set_ylim(y0 - 20, y1 + 40)
        ax.set_aspect("equal")
        da, db = cal["dut_a"], cal["dut_b"]
        ax.set_title(
            f"[CAL] {cal['name']}.gds ({cal['size_um'][0]:.0f}x{cal['size_um'][1]:.0f} um)\n"
            f"West A = {da['kind'].upper()} ({da['id']}), East B = {db['kind'].upper()} ({db['id']})",
            fontsize=8.8, fontweight="bold"
        )
        ax.grid(True, linestyle=":", alpha=0.35)
        for p in cal["pads"]:
            cx, cy = p["center_um"]
            ax.text(cx, cy, p["pin"], fontsize=6.2, ha="center", va="center", fontweight="bold", color="#111827", zorder=20)

    cols = (
        (0, "no_guard",          "NO GUARD RING"),
        (1, "with_guard_open",   "M1-M5 OPEN GUARD (REC)"),
        (2, "with_guard_closed", "M1-M5 CLOSED GUARD"),
    )
    for idx in range(4):
        for col, key, vlabel in cols:
            info = mf[key][idx]
            ax = axes[idx + 1, col]
            x0, y0, x1, y1 = draw_gds_cell(ax, info["gds_path"], show_blk=True)
            ax.set_xlim(x0 - 15, x1 + 15)
            ax.set_ylim(y0 - 15, y1 + 20)
            ax.set_aspect("equal")
            da, db = info["dut_a"], info["dut_b"]
            ax.set_title(
                f"[{vlabel}] {info['name']}.gds ({info['size_um'][0]:.0f}x{info['size_um'][1]:.0f} um)\n"
                f"A={da['id']} ({da['shape']} {da['turns']}T W{da['width_um']:.0f} D{da['inner_diam_um']:.0f}) | "
                f"B={db['id']} ({db['shape']} {db['turns']}T W{db['width_um']:.0f} D{db['inner_diam_um']:.0f})",
                fontsize=8.2, fontweight="bold"
            )
            ax.grid(True, linestyle=":", alpha=0.35)
            for p in info["pads"]:
                cx, cy = p["center_um"]
                ax.text(cx, cy, p["pin"], fontsize=5.8, ha="center", va="center", fontweight="bold", color="#111827", zorder=20)

    handles = [
        Patch(facecolor="#ef4444", alpha=0.80, label="Metal5 (Spiral / M1-M5 Guard / 80x80 Pads)"),
        Patch(facecolor="#10b981", alpha=0.75, label="Metal4 (P1/P2/CT Feeds & Underpass)"),
        Patch(facecolor="#a855f7", alpha=0.65, label="Metal3 (CT Bridge & Guard Stack)"),
        Patch(facecolor="#3b82f6", alpha=0.45, label="Metal1 (Guard Base / VSS Tie)"),
        Patch(facecolor="#facc15", alpha=0.85, label="Pad 37/0 (74x74 um Opening)"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=5, fontsize=9.0, frameon=True, bbox_to_anchor=(0.5, 0.004))

    gsp = mf["with_guard_open"][0]["guard_spec"]
    fig.suptitle(
        f"GF180MCU LC-VCO Symmetric Inductor TEG — 15 Standalone 7-Pad GDSs "
        f"(3 Matched CAL: Open/Short/Thru + 12 DUTs: no_guard / open M1-M5 / closed M1-M5, gap={gsp['gap_um']:.0f} um)",
        fontsize=13.5, fontweight="bold", y=0.994
    )
    fig.tight_layout(rect=[0, 0.025, 1, 0.985])
    out_png = os.path.join(teg_dir, "teg_7pad_overview.png")
    fig.savefig(out_png, dpi=140)
    plt.close(fig)
    print(f"[OK] Saved {out_png}")


if __name__ == "__main__":
    main()
