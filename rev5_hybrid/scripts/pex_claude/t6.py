"""TIA (schematic): operating region of every MOS at several input/output common-mode voltages.
margin = |Vds| - |Vdsat| (positive = saturation)"""
import sys
from pc import *
DEV = ["MT1", "M1P", "M1N", "ML1P", "ML1N", "M2P", "M2N", "MP2P", "MP2N", "MC1T", "MC1A", "MC1B", "MNC1A", "MNC1B", "M2R_P", "M2R_N",
       "MC2T", "MC2A", "MC2B", "MNC2A", "MNC2B", "MPCML", "MN_P1", "MP_LOC"]
for c in ("tt", "ss", "ff"):
    i, vdd = inc(c); L = plib([], noisy=False)
    rows = {}
    for vcm in (1.15, 0.8, 0.7):
        pr = "\n".join(f"print @m.xt.x{d.lower()}.m0[vds] @m.xt.x{d.lower()}.m0[vdsat] @m.xt.x{d.lower()}.m0[vgs] @m.xt.x{d.lower()}.m0[vth] @m.xt.x{d.lower()}.m0[id]" for d in DEV)
        deck = f"""* tia op {c}
{i}
{L}
VDD vdd 0 {vdd}
VCM vcm 0 {vcm}
IB vdd it 50u
VS s 0 dc {vcm}
RMP s inp 3k
RMN vcm inn 3k
XT inp inn it vcm op on vdd 0 tia_if
.control
op
print v(op) v(on) v(inp) v(xt.t1) v(xt.s1n) v(xt.c2t) v(xt.vcm2) v(xt.c1t)
{pr}
.endc
.end
"""
        o = ng(deck, f"t6_{c}")
        nodes = {m.group(1): float(m.group(2)) for m in re.finditer(r"^(v\(\S+\)) = ([-+0-9.eE]+)", o, re.M)}
        for d in DEV:
            v = {}
            for k in ("vds", "vdsat", "vgs", "vth", "id"):
                m = re.search(r"^@m\.xt\.x%s\.m0\[%s\] = ([-+0-9.eE]+)" % (d.lower(), k), o, re.M); v[k] = float(m.group(1)) if m else float("nan")
            rows.setdefault(d, []).append((abs(v["vds"]) - abs(v["vdsat"]), abs(v["vds"]), abs(v["vdsat"]), abs(v["vgs"]) - abs(v["vth"]), abs(v["id"])))
        print(f"{c} VCM {vcm}: out {nodes.get('v(op)',0):.3f} V, tail node t1 {nodes.get('v(xt.t1)',0):.3f}, stage-1 out {nodes.get('v(xt.s1n)',0):.3f}, CMFB2 tail {nodes.get('v(xt.c2t)',0):.3f}, vcm2 {nodes.get('v(xt.vcm2)',0):.3f} V")
    print(f"{c}: device  | margin |Vds|-|Vdsat| at VCM 1.15 / 0.8 / 0.7 V  (|Vds|, |Vdsat| at 0.8 V; Id at 0.8 V)")
    for d in DEV:
        r = rows[d]; flag = "  <-- NOT saturated" if min(x[0] for x in r) < 0 else ("  (margin < 0.1 V)" if min(x[0] for x in r) < 0.1 else "")
        print(f"   {d:6s} | {r[0][0]:+.3f} / {r[1][0]:+.3f} / {r[2][0]:+.3f} V   (Vds {r[1][1]:.3f}, Vdsat {r[1][2]:.3f}, Id {r[1][4]*1e6:.0f} uA){flag}")
