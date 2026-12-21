"""Bonding table and diagram of the 0p5x1 chip (rev5_hybrid/chip/final_r5_0p5x1): every bond pad with its signal, the
net of the wafer.space run-2 0p5x1 chip-on-board mezzanine (pad ring U102 of run-2/0p5x1-cob/mezzanine-0p5x1.kicad_pcb,
github.com/wafer-space/chip-on-board-wire-bonded-pcbs) and the pin of its 70-pin connector.
Output: doc/bonding_0p5x1.csv, doc/bonding_0p5x1.png.   usage: python3 scripts/schem/bond_diagram_0p5x1.py"""
import csv, re, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[2]
CHIP = ROOT / "rev5_hybrid/chip"; DOC = ROOT / "doc"
sys.path.insert(0, str(ROOT / "pcb/breakout_0p5x1/scripts"))
import pinmap

# pad ring U102, pads 1..72 counter-clockwise from the south-west corner (south west->east, east south->north,
# north east->west, west north->south) = the order of the table
COB = (["clk", "rst_n", "in_0", "GND", "VDD_IO_3", "in_1", "in_2", "in_3"] +
       ["bidir_0", "bidir_1", "GND", "VDD_IO_0"] + ["bidir_%d" % i for i in range(2, 11)] + ["GND", "PWR_AUX_0"] +
       ["bidir_%d" % i for i in range(11, 20)] + ["GND", "VDD_CORE_0", "bidir_20", "bidir_21"] +
       ["an_0", "an_1", "an_2", "VDD_IO_1", "GND", "an_3", "an_4", "an_5"] +
       ["bidir_22", "bidir_23", "VDD_IO_2", "GND"] + ["bidir_%d" % i for i in range(24, 33)] + ["PWR_AUX_1", "GND"] +
       ["bidir_%d" % i for i in range(33, 41)] + ["VDD_CORE_1", "GND", "bidir_41", "bidir_42", "bidir_43"])
assert len(COB) == 72
CONN = {}
for pin, net in pinmap._MEZZ.items():
    CONN.setdefault(net, []).append(pin)
SIG = {"clk_pad": "SCLK", "rst_n_pad": "RST_N", "inputs[0].pad": "SDI", "inputs[1].pad": "CS_N",
       "bidir[0].pad": "I_SIGN", "bidir[1].pad": "I_MAG", "bidir[2].pad": "Q_SIGN", "bidir[3].pad": "Q_MAG",
       "bidir[4].pad": "CLKOUT 16.368 MHz", "bidir[5].pad": "SDO (SPI readback)", "vctrl_pad": "VCTRL monitor",
       # test pads (2026-11-30)
       "bidir[6].pad": "REFCK_T (test: reference clock)", "bidir[7].pad": "FB_T (test: PLL divider output)",
       "tpad[0].pad": "ATI (test: IF I, single ended)", "tpad[1].pad": "ATQ (test: IF Q, single ended)",
       "tpad[2].pad": "AMUX (test: DC mux)", "tpad[3].pad": "VBGT (test: bandgap voltage)", "tpad[4].pad": "IBIAS (test: 50 uA bias current)"}
# probe pads inside the macro (chip coordinates of the 70 um openings, west -> east), row centre y
PROBE = [("VSS", 811.6), ("IF I+", 911.7), ("IF I-", 1011.8), ("IF Q+", 1111.9), ("IF Q-", 1212.0), ("AMUX", 1312.1), ("VBGT", 1412.2)]
PROBE_Y = 2770.11
COBV = "COB supply pad, cut off (not used)"
AFE_N = ["REFIN (TCXO, AC coupled)", "AFCOUT (TCXO pull)", "VDDV 3.3 V (VCO / PLL)", "VSS", COBV, "VDDA 3.3 V (analog)", "RFIN", "VSS"]   # west -> east


def main():
    t = (CHIP / "final_r5_0p5x1/def/chip_top.def").read_text()
    unit = int(re.search(r"UNITS DISTANCE MICRONS (\d+)", t).group(1))
    die = [int(v) / unit for v in re.search(r"DIEAREA \( (\d+) (\d+) \) \( (\d+) (\d+) \)", t).groups()]
    comp = t[t.index("COMPONENTS"):t.index("END COMPONENTS")]
    pads = []; macro = None
    for m in re.finditer(r"- (\S+) (\S+)\s*\+ (?:FIXED|PLACED) \( (-?\d+) (-?\d+) \) (\w+)", comp):
        inst, cell, x, y, o = m.groups(); inst = inst.replace("\\", ""); x, y = int(x) / unit, int(y) / unit
        if cell == "gnss_afe_analog_r5":
            macro = (x, y)
        if cell == "gf180mcu_gnss_io__afe_n":
            for k, s in enumerate(AFE_N):
                pads.append(dict(side="N", x=x + 37.5 + 138.0 * k, y=5064.0, signal=s, inst="afe_n_pad[%d]" % k, cell=cell))
        elif inst.endswith(".pad") or inst in ("clk_pad", "rst_n_pad", "vctrl_pad"):
            if x < 100: side, px, py = "W", 58.0, y + 37.5
            elif x > die[2] - 400: side, px, py = "E", 1878.0, y + 37.5
            elif y < 100: side, px, py = "S", x + 37.5, 58.0
            else: side, px, py = "N", x + 37.5, 5064.0
            if inst.startswith("nc["): s = "not used (for the other design)"
            elif inst.startswith("cobvdd"): s = COBV
            elif inst.startswith("dvdd") and (py < 2700 or side == "S"): s = "DVDD of the south part (COB supply rail, not connected to the design)"
            elif inst.startswith("dvss") and (py < 2700 or side == "S"): s = "DVSS (south part)"
            elif inst.startswith("dvdd"): s = "DVDD 3.3 V (digital)"
            elif inst.startswith("dvss"): s = "DVSS"
            else: s = SIG[inst]
            pads.append(dict(side=side, x=px, y=py, signal=s, inst=inst, cell=cell))
    order = (sorted([p for p in pads if p["side"] == "S"], key=lambda p: p["x"]) + sorted([p for p in pads if p["side"] == "E"], key=lambda p: p["y"]) +
             sorted([p for p in pads if p["side"] == "N"], key=lambda p: -p["x"]) + sorted([p for p in pads if p["side"] == "W"], key=lambda p: -p["y"]))
    assert len(order) == 72, len(order)
    bad = []
    for n, (p, net) in enumerate(zip(order, COB), 1):
        p["no"] = n; p["cob"] = net; p["pins"] = "/".join(str(q) for q in sorted(CONN[net]))
        gnd = p["signal"] in ("VSS", "DVSS", "DVSS (south part)"); cut = p["signal"] == COBV or p["signal"].startswith("DVDD of the south")
        # rule: COB GND pads <-> dvss / VSS, COB supply pads <-> cut-off dvdd cell, and nothing else on them
        if net == "GND" and not gnd: bad.append((n, p["signal"], net))             # a COB GND pad must be a ground pad
        if net.startswith(("VDD", "PWR")) != cut: bad.append((n, p["signal"], net))  # COB supply pads: cut off, and only those
    with open(DOC / "bonding_0p5x1.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["no", "side", "x_um", "y_um", "signal", "instance", "cell", "cob_net", "cob_connector_pin"])
        for p in order:
            w.writerow([p["no"], p["side"], "%.1f" % p["x"], "%.1f" % p["y"], p["signal"], p["inst"], p["cell"], p["cob"], p["pins"]])
    fig, ax = plt.subplots(figsize=(9, 20)); ax.set_aspect("equal")
    ax.add_patch(Rectangle((0, 0), die[2], die[3], fill=False, lw=1.5))
    if macro: ax.add_patch(Rectangle(macro, 1014.6, 2007.0, fc="#dde8f5", ec="#5577aa")); ax.text(macro[0] + 507, macro[1] + 1100, "gnss_afe_analog_r5", ha="center", fontsize=9, color="#335")
    ax.add_patch(Rectangle((410, 442), 1116, 2497 - 442, fc="#f4f4f4", ec="#bbb", ls="--")); ax.text(968, 1500, "free for the other design\n(core y 442 .. 2497 um)", ha="center", fontsize=9, color="#777")
    for p in order:
        used = not p["signal"].startswith(("not used", "DVDD of the south", "DVSS (south"))
        if p["signal"].startswith("DVDD of the south"): p = dict(p, signal="(DVDD, south part)")
        if p["signal"] == COBV: p = dict(p, signal="(COB VDD, cut off)")
        col = "#e9a" if p["signal"].startswith(("(COB", "(DVDD")) else "#999" if p["signal"].startswith("DVSS (south") else "#c33" if p["signal"].startswith(("VDD", "DVDD")) else "#333" if p["signal"] in ("VSS", "DVSS") else "#27a" if used else "#bbb"
        ax.add_patch(Rectangle((p["x"] - 30, p["y"] - 30), 60, 60, fc=col, ec="k", lw=0.4))
        lab = "%d %s  [%s, pin %s]" % (p["no"], p["signal"].split(" (")[0], p["cob"], p["pins"]) if used else "%d  [%s]" % (p["no"], p["cob"])
        fs = 6.2 if used else 4.6; c = "k" if used else "#888"
        if p["side"] == "W": ax.text(p["x"] - 45, p["y"], lab, ha="right", va="center", fontsize=fs, color=c)
        elif p["side"] == "E": ax.text(p["x"] + 45, p["y"], lab, ha="left", va="center", fontsize=fs, color=c)
        elif p["side"] == "N": ax.text(p["x"], p["y"] + 45, lab, ha="left", va="bottom", fontsize=fs, color=c, rotation=60)
        else: ax.text(p["x"], p["y"] - 45, lab, ha="right", va="top", fontsize=fs, color=c, rotation=60)
    for name, px in PROBE:
        ax.add_patch(Rectangle((px - 40, PROBE_Y - 40), 80, 80, fc="#f0c040", ec="k", lw=0.4))
        ax.text(px, PROBE_Y + 50, name, ha="left", va="bottom", fontsize=4.6, rotation=60)
    ax.text(1112, PROBE_Y - 75, "probe pads 80 um, pitch 100.1 um", ha="center", va="top", fontsize=5.5, color="#864")
    ax.set_xlim(-1500, die[2] + 1500); ax.set_ylim(-700, die[3] + 900); ax.axis("off")
    ax.set_title("GNSS AFE rev.5, slot 0p5x1: bond pads (signal [COB mezzanine net, connector pin])", fontsize=10)
    fig.savefig(DOC / "bonding_0p5x1.png", dpi=170, bbox_inches="tight")
    print("pads", len(order), "conflicts with the COB supply / ground pads:", bad if bad else "none")


if __name__ == "__main__":
    main()
