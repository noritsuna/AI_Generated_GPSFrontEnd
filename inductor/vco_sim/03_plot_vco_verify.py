#!/usr/bin/env python3
"""Plot 2x2 engineering summary of GF180MCU MOS characterization & LC-VCO verification."""
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

DIR = os.path.dirname(os.path.abspath(__file__))
mos = json.load(open(os.path.join(DIR, "mos_char_results.json")))
vco = json.load(open(os.path.join(DIR, "lcvco_verify_results.json")))

fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.5), dpi=150)
fig.suptitle("GF180MCU 3.3V RF CMOS Characterization & 3.143 GHz LC-VCO Verification (11kA OpenEMS Models)",
             fontsize=13, fontweight="bold")

# Panel 1: nfet_03v3 vs pfet_03v3 fT and gm/Id vs Veff
ax = axes[0, 0]
nv = [r["Veff_V"] for r in mos["nfet_03v3_L0p28"]]
nft = [r["fT_GHz"] for r in mos["nfet_03v3_L0p28"]]
pv = [r["Veff_V"] for r in mos["pfet_03v3_L0p28"]]
pft = [r["fT_GHz"] for r in mos["pfet_03v3_L0p28"]]
ngmid = [r["gm_over_Id_1_V"] for r in mos["nfet_03v3_L0p28"]]
pgmid = [r["gm_over_Id_1_V"] for r in mos["pfet_03v3_L0p28"]]

ax.plot(nv, nft, "b-o", lw=2, ms=5, label="nfet_03v3 fT (L=0.28u)")
ax.plot(pv, pft, "r-s", lw=2, ms=5, label="pfet_03v3 fT (L=0.28u)")
ax.axvspan(0.15, 0.25, color="#fef08a", alpha=0.45, label="Textbook Veff opt (0.15-0.25V)")
ax.axhline(3.143, color="gray", ls="--", lw=1.2, label="f_osc = 3.143 GHz")
ax.set_xlabel("Overdrive Voltage Veff = |Vgs| - |Vth| [V]")
ax.set_ylabel("Cutoff Frequency fT [GHz]")
ax.set_title("1. GF180MCU 3.3V MOS fT & Optimal Wp/Wn = 3.06x")
ax.grid(True, alpha=0.3)
ax2 = ax.twinx()
ax2.plot(nv, ngmid, "b--", alpha=0.55, lw=1.3, label="nfet gm/Id")
ax2.plot(pv, pgmid, "r--", alpha=0.55, lw=1.3, label="pfet gm/Id")
ax2.set_ylabel("gm / Id [V^-1]", color="#475569")
ax.legend(loc="upper left", fontsize=7.5)

# Panel 2: I-limited -> V-limited bias sweep on L3 Complementary CMOS
ax = axes[0, 1]
bs = vco["bias_sweep_L3_comp_cmos"]
it = [r["Itail_mA"] for r in bs]
vpp = [r["Vdiff_pp_V"] for r in bs]
hd2 = [r["HD2_se_dBc"] for r in bs]
ax.plot(it, vpp, "b-o", lw=2.2, ms=6, label="Vdiff_pp [V]")
ax.axvline(4.0, color="#16a34a", ls="--", lw=1.5, label="Optimal knee (Itail=4.0mA, HD2=-46.8dBc)")
ax.set_xlabel("Tail Bias Current Itail [mA]")
ax.set_ylabel("Differential Tank Swing Vdiff_pp [V]", color="b")
ax.set_title("2. L3 Comp CMOS Bias Sweep (I-Limited -> V-Limited)")
ax.grid(True, alpha=0.3)
ax2 = ax.twinx()
ax2.plot(it, hd2, "m-^", lw=1.8, ms=6, label="Single-Ended HD2 [dBc]")
ax2.set_ylabel("Single-Ended HD2 [dBc] (lower = more symmetric)", color="m")
ax.legend(loc="upper left", fontsize=7.5)
ax2.legend(loc="lower right", fontsize=7.5)

# Panel 3: Inductor capacitance budget (Cavail for SC bank + varactor @ 3.143 GHz)
ax = axes[1, 0]
ic = vco["inductor_topology_comparison"]
names = [f"{r['ind']}\n({r['Ls_nH']:.2f}nH)" for r in ic]
x = np.arange(len(names))
w = 0.36
c_cmos = [r["comp_cmos_Cavail_fF"] for r in ic]
c_nmos = [r["nmos_ldo1v8_Cavail_fF"] for r in ic]
b1 = ax.bar(x - w/2, c_cmos, w, color="#2563eb", label="Comp CMOS (3.3V, 3mA)")
b2 = ax.bar(x + w/2, c_nmos, w, color="#f97316", label="NMOS-only (1.8V LDO, 5mA)")
ax.axhline(450, color="#dc2626", ls="--", lw=1.3, label="4-bit SC + Varactor min budget (~450 fF)")
for b in list(b1) + list(b2):
    ax.text(b.get_x() + b.get_width()/2, b.get_height() + 18, f"{b.get_height():.0f}", ha="center", fontsize=7.5)
ax.set_xticks(x)
ax.set_xticklabels(names, fontsize=8.5)
ax.set_ylabel("Available Tuning Cap Budget C_avail [fF]")
ax.set_title("3. Tuning Capacitance Budget @ 3.143 GHz (incl. 80fF Div Load)")
ax.set_ylim(0, 1300)
ax.grid(True, axis="y", alpha=0.3)
ax.legend(fontsize=7.5)

# Panel 4: 5-Corner PVT Tuning Range & 3.143 GHz Coverage (L3 Comp CMOS, 4-bit MIM SC + AMOS)
ax = axes[1, 1]
pvts = vco["pvt_corners_L3_comp_cmos"]
y = np.arange(len(pvts))
for i, r in enumerate(pvts):
    ax.barh(i, r["f_max_GHz"] - r["f_min_GHz"], left=r["f_min_GHz"], height=0.52,
            color="#10b981" if r["covers_3p143G"] else "#ef4444", alpha=0.82, edgecolor="#064e3b")
    ax.text(r["f_min_GHz"] - 0.015, i, f"{r['f_min_GHz']:.2f}", ha="right", va="center", fontsize=8)
    ax.text(r["f_max_GHz"] + 0.015, i, f"{r['f_max_GHz']:.2f} GHz  (Vpp={r['mid_Vdiff_pp']:.2f}V, HD2={r['mid_HD2_dBc']:.0f}dBc)",
            ha="left", va="center", fontsize=7.8)
ax.axvline(3.142656, color="#dc2626", ls="--", lw=1.8, label="Target 2*f_LO = 3.143 GHz")
ax.set_yticks(y)
ax.set_yticklabels([r["corner"] for r in pvts], fontsize=8.5)
ax.set_xlim(2.65, 4.15)
ax.set_xlabel("Oscillation Frequency Range (4-bit MIM SC + AMOS Varactor) [GHz]")
ax.set_title("4. Full 5-Corner PVT Coverage (L3 Comp CMOS, ALL PASS)")
ax.grid(True, axis="x", alpha=0.3)
ax.legend(loc="lower right", fontsize=8)

plt.tight_layout(rect=[0, 0, 1, 0.96])
out_png = os.path.join(DIR, "lcvco_verify_summary.png")
plt.savefig(out_png, dpi=150)
plt.close(fig)
print(f"[OK] Saved {out_png}")
