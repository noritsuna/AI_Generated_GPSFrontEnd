"""cp_r5 (schematic): UP and DN current against the output voltage (DC), and the VDS margin of the current sources"""
import os, re, sys, numpy as np
sys.path.insert(0, os.path.expanduser("~/GPS/rev5_hybrid/scripts/pex_claude"))
import pc
pc.HERE = os.path.dirname(os.path.abspath(__file__))
for c, vdd, temp in (("tt", 3.3, 27), ("ss", 3.0, -40), ("ss", 3.0, 85), ("ff", 3.6, 85)):
    i, _ = pc.inc(c); i = re.sub(r"\.temp -?\d+", ".temp %d" % temp, i).replace(".option klu", "")
    res = {}
    for mode, upb, dn in (("up", 0, 0), ("dn", vdd, vdd)):
        deck = f"""* cp {c} {mode}
{i}
{pc.lib()}
VDD vdd 0 {vdd}
IB vdd iref 47.2u
VUPB upb 0 {upb}
VDN dn 0 {dn}
VDNB dnb 0 {vdd - dn}
VICP icp2 0 0
VO out 0 1.4
XCP upb dn dnb iref icp2 out vdd 0 cp_r5
.control
set num_threads=2
dc VO 0.4 {vdd - 0.4} 0.1
print i(VO)
.endc
.end
"""
        o = pc.ng(deck, "cpm", 600)
        res[mode] = {round(float(a), 2): float(b) for a, b in re.findall(r"^\d+\s+([-+0-9.e]+)\s+([-+0-9.e]+)\s*$", o, re.M)}
    vs = sorted(res["up"])
    print(f"{c} {vdd} V {temp} C: " + "  ".join("%.1fV up %.1f dn %.1f (%+.1f%%)" % (v, abs(res["up"][v])*1e6, abs(res["dn"][v])*1e6,
          (abs(res["up"][v]) - abs(res["dn"][v]))/abs(res["dn"][v])*100) for v in vs if round(v*10) in (5, 8, 11, 14, 17, 20, 23, 26)), flush=True)
