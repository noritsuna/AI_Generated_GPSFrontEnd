"""VCO PEX: sensitivity of the frequency to the supply VDDV at fixed VBP - VDDV (the loop filter refers VBP to VDDV), and at
fixed VBP (2026-11-30).  usage: v5.py corner band vbp"""
import sys
from pc import *
c = sys.argv[1]; band = int(sys.argv[2]); vbp = float(sys.argv[3]); i, vdd = inc(c); L = plib(['vco_maneatis4'], noisy=False)
def fvco(v, vb):
    deck = f"""* vco supply {c}
{i}
{L}
VDD vdd 0 {v}
VVBP vbp 0 {vb:.4f}
IB vdd iref 50u
VB0 b0 0 {v if band & 1 else 0}
VB1 b1 0 {v if band & 2 else 0}
""" + "\n".join(f"CL{k} p{k} 0 15f" for k in range(8)) + f"""
CLD ck 0 15f
XVCO vbp iref b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck vdd 0 vco_maneatis4
.control
set num_threads=2
tran 5p 80n uic
meas tran t1 when v(p0)={v/2:.3f} rise=1 from=40n to=79n
meas tran t2 when v(p0)={v/2:.3f} rise=21 from=40n to=79n
.endc
.end
"""
    o = ng(deck, f"v5_{c}"); return 20e-6/(g(o, "t2") - g(o, "t1"))
dv = 0.05; f0 = fvco(vdd, vbp)
fa = (fvco(vdd + dv, vbp + dv) - fvco(vdd - dv, vbp - dv))/(2*dv); fb = (fvco(vdd + dv, vbp) - fvco(vdd - dv, vbp))/(2*dv)
print(f"{c} band {band} VBP {vbp} V: f {f0:.1f} MHz; supply sensitivity with VBP following VDDV (loop filter to VDDV): {fa:+.0f} MHz/V ({fa/f0*100:+.1f} %/V); with VBP fixed to ground: {fb:+.0f} MHz/V", flush=True)
