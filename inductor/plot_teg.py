#!/usr/bin/env python3
"""Render high-resolution layout floorplan, detail views, and EM summary plots for Inductor TEG."""
import argparse
import json
import os

import klayout.db as db
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPoly, Rectangle


LAYER_STYLE = [
    ("Metal1", (34, 0), "#3b82f6", 0.35, 1),   # Blue (guard ring & M1 shield)
    ("Metal3", (42, 0), "#a855f7", 0.65, 2),   # Purple (CT bridge)
    ("Metal4", (46, 0), "#10b981", 0.75, 3),   # Emerald (crossovers & gnd bus)
    ("Metal5", (81, 0), "#ef4444", 0.80, 4),   # Red (spiral & pads)
    ("Pad",    (37, 0), "#facc15", 0.85, 5),   # Yellow (passivation opening)
]


def draw_gds_cell(ax, gds_path: str, show_blk: bool = False):
    ly = db.Layout()
    ly.read(gds_path)
    top = ly.top_cell()
    dbu = ly.dbu

    for name, (l, d), color, alpha, z in LAYER_STYLE:
        li = ly.find_layer(l, d)
        if li is None:
            continue
        reg = db.Region(top.begin_shapes_rec(li)).merged()
        for p in reg.each():
            if p.holes() > 0:
                sub = db.Region(p).decompose_trapezoids_to_region()
                for sp in sub.each():
                    pts = [(pt.x * dbu, pt.y * dbu) for pt in sp.each_point_hull()]
                    ax.add_patch(MplPoly(pts, closed=True, facecolor=color, edgecolor="none", alpha=alpha, zorder=z))
            else:
                pts = [(pt.x * dbu, pt.y * dbu) for pt in p.each_point_hull()]
                ax.add_patch(MplPoly(pts, closed=True, facecolor=color, edgecolor="none", alpha=alpha, zorder=z))

    if show_blk:
        li = ly.find_layer(81, 5)
        if li is not None:
            for p in db.Region(top.begin_shapes_rec(li)).each():
                bb = p.bbox()
                ax.add_patch(Rectangle((bb.left * dbu, bb.bottom * dbu), bb.width() * dbu, bb.height() * dbu,
                                       facecolor="none", edgecolor="#64748b", linestyle="--", linewidth=0.7, zorder=0))

    bb = top.bbox()
    return bb.left * dbu, bb.bottom * dbu, bb.right * dbu, bb.top * dbu


def plot_floorplan(teg_dir: str, top_name: str = "ind_teg_top"):
    manifest_path = os.path.join(teg_dir, f"{top_name}_manifest.json")
    with open(manifest_path) as f:
        mf = json.load(f)

    fig, ax = plt.subplots(figsize=(7.5, 13.5), dpi=180)
    x0, y0, x1, y1 = draw_gds_cell(ax, mf["top_gds"], show_blk=True)

    # Overlay slot 0p5x1 south empty core budget (1052 x 2333 um)
    sw, sh = mf["slot_0p5x1_south_core_um"]
    dx = (sw - (x1 - x0)) / 2.0
    dy = (sh - (y1 - y0)) / 2.0
    ax.add_patch(Rectangle((-dx, -dy), sw, sh, facecolor="none", edgecolor="#0f172a",
                           linestyle=":", linewidth=1.6, zorder=10,
                           label=f"slot 0p5x1 south core ({sw:.0f} x {sh:.0f} um)"))

    for c in mf["cells"]:
        ox, oy = c["origin_um"]
        lbl = f"[{c['id']}] {c['name'].replace('teg_', '')}"
        if "coil" in c:
            co = c["coil"]
            lbl += f"\nL≈{co['analytical_estimate']['L_mohan_nH']:.2f} nH ({co['shape']} {co['turns']}T W{co['width_um']:.0f} D{co['inner_diam_um']:.0f})"
        ax.text(ox, oy - 75, lbl, fontsize=7.0, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="#334155", alpha=0.88),
                zorder=12)

    ax.set_xlim(-dx - 30, sw - dx + 30)
    ax.set_ylim(-dy - 30, sh - dy + 30)
    ax.set_aspect("equal")
    ax.set_xlabel("X [um]")
    ax.set_ylabel("Y [um]")
    # Legend swatches
    from matplotlib.patches import Patch
    handles = [
        Patch(facecolor="#ef4444", alpha=0.8, label="Metal5 (Spiral / Feed / Pads)"),
        Patch(facecolor="#10b981", alpha=0.75, label="Metal4 (Underpass / GND Bus)"),
        Patch(facecolor="#a855f7", alpha=0.65, label="Metal3 (CT Bridge)"),
        Patch(facecolor="#3b82f6", alpha=0.45, label="Metal1 (Guard Ring / Pad Shield)"),
        Patch(facecolor="#facc15", alpha=0.85, label="Pad 37/0 (50x50 um Opening)"),
    ]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.005),
              ncol=2, fontsize=7.5, framealpha=0.95)
    ax.set_title(
        f"GF180MCU LC-VCO Symmetric Inductor TEG ({mf['total_size_um'][0]:.0f} x {mf['total_size_um'][1]:.0f} um)\n"
        f"10 Cells (7 DUTs + OPEN/SHORT/THRU) | 100 um GSG | W-E 420 um | dX=520, dY=450 um",
        fontsize=10.0, fontweight="bold", pad=46
    )
    ax.grid(True, linestyle=":", alpha=0.35)
    fig.tight_layout()
    out_png = os.path.join(teg_dir, f"{top_name}_floorplan.png")
    fig.savefig(out_png, dpi=180)
    plt.close(fig)
    print(f"[OK] Saved {out_png}")


def plot_details(teg_dir: str, top_name: str = "ind_teg_top"):
    manifest_path = os.path.join(teg_dir, f"{top_name}_manifest.json")
    with open(manifest_path) as f:
        mf = json.load(f)

    pick = ["OP", "SH", "TH", "L1", "L3", "L4", "L5", "L7"]
    by_id = {c["id"]: c for c in mf["cells"]}
    fig, axes = plt.subplots(2, 4, figsize=(16, 8.2), dpi=160)
    for ax, cid in zip(axes.flat, pick):
        c = by_id[cid]
        gds = os.path.join(teg_dir, "cells", f"{c['name']}.gds")
        x0, y0, x1, y1 = draw_gds_cell(ax, gds, show_blk=True)
        ax.set_xlim(x0 - 10, x1 + 10)
        ax.set_ylim(-145, 325)
        ax.set_aspect("equal")
        title = f"[{cid}] {c['name'].replace('teg_', '')}"
        if "coil" in c:
            co = c["coil"]
            title += f"\n{co['shape']} N={co['turns']} W={co['width_um']:.0f} Din={co['inner_diam_um']:.0f} (L≈{co['analytical_estimate']['L_mohan_nH']:.2f}nH)"
        ax.set_title(title, fontsize=8.5, fontweight="bold")
        ax.grid(True, linestyle=":", alpha=0.3)
        ax.tick_params(labelsize=7)

    fig.suptitle("GF180MCU LC-VCO Inductor TEG — Calibration Standards & Representative DUT Cells",
                 fontsize=12, fontweight="bold")
    fig.tight_layout()
    out_png = os.path.join(teg_dir, f"{top_name}_details.png")
    fig.savefig(out_png, dpi=160)
    plt.close(fig)
    print(f"[OK] Saved {out_png}")


def plot_em_summary(teg_dir: str, top_name: str = "ind_teg_top"):
    """Plot L_diff(f), Q_diff(f), R_diff(f) comparison for all 7 DUTs (11K & 30K if available)."""
    bare_dir = os.path.join(teg_dir, "bare")
    manifest_path = os.path.join(teg_dir, f"{top_name}_manifest.json")
    with open(manifest_path) as f:
        mf = json.load(f)

    duts = [c for c in mf["cells"] if c["kind"] == "dut"]
    colors = ["#2563eb", "#dc2626", "#059669", "#d97706", "#7c3aed", "#0891b2", "#db2777"]

    for mopt, mtitle in (("11k", "gf180mcuD 11kA (1.0 um Metal5)"), ("30k", "30kA Thick Top Metal (3.0 um Metal5)")):
        loaded = []
        for idx, c in enumerate(duts):
            bare_name = c["name"].replace("teg_", "bare_")
            # Prefer 2port if available, else diff
            p2 = os.path.join(bare_dir, f"{bare_name}_{mopt}_2port_em.json")
            pd = os.path.join(bare_dir, f"{bare_name}_{mopt}_diff_em.json")
            jp = p2 if os.path.exists(p2) else (pd if os.path.exists(pd) else None)
            if jp:
                with open(jp) as jf:
                    loaded.append((c, json.load(jf), colors[idx % len(colors)]))
        if not loaded:
            continue

        fig, (axL, axQ, axR) = plt.subplots(1, 3, figsize=(15.5, 4.8), dpi=170)
        for c, em, col in loaded:
            f_ghz = np.asarray(em["freq_GHz"])
            L = np.asarray(em["L_diff_nH"])
            Q = np.asarray(em["Q_diff"])
            R = np.asarray(em["R_diff_ohm"])
            mask = (f_ghz >= 0.5) & (f_ghz <= 12.0)
            co = c["coil"]
            lbl = f"{c['id']}: {co['shape']} {co['turns']}T W{co['width_um']:.0f} D{co['inner_diam_um']:.0f}"
            axL.plot(f_ghz[mask], L[mask], color=col, lw=1.8, label=lbl)
            axQ.plot(f_ghz[mask], Q[mask], color=col, lw=1.8, label=lbl)
            axR.plot(f_ghz[mask], R[mask], color=col, lw=1.8, label=lbl)

        for ax, yl, title, ylim in (
            (axL, "Differential Inductance L_diff [nH]", "L_diff(f)", (0, 6.5)),
            (axQ, "Differential Quality Factor Q_diff", "Q_diff(f)", (0, 18 if mopt == "30k" else 12)),
            (axR, "Differential Resistance R_diff [Ohm]", "R_diff(f)", (0, 45 if mopt == "11k" else 25)),
        ):
            ax.axvline(3.143, color="#111827", linestyle="--", lw=1.1, alpha=0.7, label="2xLO 3.143 GHz" if ax is axL else None)
            ax.axvline(1.575, color="#6b7280", linestyle=":", lw=1.0, alpha=0.7, label="GPS L1 1.575 GHz" if ax is axL else None)
            ax.set_xlabel("Frequency [GHz]")
            ax.set_ylabel(yl)
            ax.set_title(title, fontweight="bold")
            ax.set_xlim(0.5, 12.0)
            ax.set_ylim(*ylim)
            ax.grid(True, linestyle=":", alpha=0.45)

        axL.legend(fontsize=7.5, loc="upper left", framealpha=0.9)
        fig.suptitle(f"LC-VCO Symmetric Inductor TEG — OpenEMS 3D FDTD Summary ({mtitle})",
                     fontsize=12, fontweight="bold")
        fig.tight_layout()
        out_png = os.path.join(teg_dir, f"{top_name}_em_{mopt}.png")
        fig.savefig(out_png, dpi=170)
        plt.close(fig)
        print(f"[OK] Saved {out_png}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--teg-dir", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "teg"))
    p.add_argument("--top-name", default="ind_teg_top")
    p.add_argument("--em-only", action="store_true")
    args = p.parse_args()
    if not args.em_only:
        plot_floorplan(args.teg_dir, args.top_name)
        plot_details(args.teg_dir, args.top_name)
    plot_em_summary(args.teg_dir, args.top_name)


if __name__ == "__main__":
    main()
