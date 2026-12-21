"""VCO PEX: tuning curve f(VBP) of every band in one corner (2026-11-30) -> v3_<corner>.json
Used for the loop gain of the PLL (K_VCO at lock) and for the band-selection check.  usage: v3.py corner"""
import sys, json
from pc import *
c = sys.argv[1]; i, vdd = inc(c); L = plib(['vco_maneatis4'], noisy=False)
def fvco(band, vbp):
    loads = "\n".join(f"CL{k} p{k} 0 15f" for k in range(8))
    deck = f"""* vco {c}
{i}
{L}
VDD vdd 0 {vdd}
VVBP vbp 0 {vbp:.4f}
IB vdd iref 50u
VB0 b0 0 {vdd if band & 1 else 0}
VB1 b1 0 {vdd if band & 2 else 0}
{loads}
CLD ck 0 15f
XVCO vbp iref b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck vdd 0 vco_maneatis4
.control
set num_threads=1
tran 15p 60n uic
meas tran t1 when v(p0)={vdd/2:.3f} rise=1 from=40n to=59n
meas tran t2 when v(p0)={vdd/2:.3f} rise=6 from=40n to=59n
.endc
.end
"""
    o = ng(deck, f"v3_{c}"); per = (g(o, "t2") - g(o, "t1"))/5
    return 1e-6/per if per == per and per > 0 else 0.0
res = {}
for band in range(4):
    res[band] = []
    for vbp in np.arange(0.5, vdd - 0.25, 0.2):
        f = fvco(band, float(vbp)); res[band].append((round(float(vbp), 3), f))
        print(f"{c} band {band} VBP {vbp:.2f} V: {f:.1f} MHz", flush=True)
    json.dump(res, open(f"{HERE}/v3_{c}.json", "w"))
