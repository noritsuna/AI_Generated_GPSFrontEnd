"""VCO PEX alone: band and VBP for 785.664 MHz in each corner.  usage: v1.py corner"""
import sys
from pc import *
c = sys.argv[1]; i, vdd = inc(c); L = plib(['vco_maneatis4'], noisy=False); F0 = 785.664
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
set num_threads=2
tran 15p 60n uic
meas tran t1 when v(p0)={vdd/2:.3f} rise=1 from=40n to=59n
meas tran t2 when v(p0)={vdd/2:.3f} rise=6 from=40n to=59n
meas tran tf when v(p0)={vdd/2:.3f} fall=1 from=t1 to=59n
meas tran idd avg i(VDD) from=40n to=59n
.endc
.end
"""
    o = ng(deck, f"v1_{c}"); per = (g(o, "t2") - g(o, "t1"))/5
    return 1e-6/per, (g(o, "tf") - g(o, "t1"))/per*100, -g(o, "idd")*1e3
for band in ({"tt": (1,), "ss": (3,), "ff": (0,)}[c]):
    a, b = {"tt": (1.1, 1.9), "ss": (0.9, 1.3), "ff": (1.9, 2.3)}[c]; fa, _, _ = fvco(band, a); fb, _, _ = fvco(band, b)
    print(f"{c} band {band}: VBP {a} -> {fa:.1f} MHz, VBP {b} -> {fb:.1f} MHz", flush=True)
    if not (min(fa, fb) < F0 < max(fa, fb)) or fa != fa or fb != fb: continue
    for it in range(4):
        v = a + (F0 - fa)*(b - a)/(fb - fa); f, d, idd = fvco(band, v)
        print(f"   VBP {v:.4f} -> {f:.2f} MHz, duty {d:.1f} %, I {idd:.1f} mA", flush=True)
        if abs(f - F0) < 0.3: break
        if (f - F0)*(fa - F0) > 0: a, fa = v, f
        else: b, fb = v, f
    print(f"RESULT {c} {band} {v:.4f} {f:.2f}", flush=True); break
