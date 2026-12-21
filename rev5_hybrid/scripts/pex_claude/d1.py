"""VCO (schematic): LO duty for skewed buffer stages.  variants: (N2, P2, N3, P3) widths in um of the last two inverters"""
import sys
from pc import *
VAR = {"base": (6, 12, 6, 12), "A": (6, 12, 4, 18), "B": (9, 8, 4, 18), "C": (8, 9, 4.5, 16), "D": (10, 7, 3.5, 20)}
def lib(v):
    n2, p2, n3, p3 = VAR[v]; t = plib([], noisy=False)
    inv = lambda n, wn, wp: f".subckt {n} A Y VDD VSS\nXMN Y A VSS VSS nfet_03v3 L=0.28u W={wn:g}u nf=2 m=1\nXMP Y A VDD VDD pfet_03v3 L=0.28u W={wp:g}u nf=4 m=1\n.ends\n"
    m = re.search(r"^\.subckt lo_diff2se .*?^\.ends", t, re.M | re.S); b = m.group(0)
    for n, s in (("XIP3", "k3"), ("XIN3", "k3"), ("XIP2", "k2"), ("XIN2", "k2")):
        b, q = re.subn(r"(^%s .* )inv_lo2$" % n, r"\g<1>inv_lo_%s" % s, b, flags=re.M); assert q == 1
    return t.replace(m.group(0), b) + "\n" + inv("inv_lo_k2", n2, p2) + inv("inv_lo_k3", n3, p3)
for c, band, vbps in (("tt", 1, (1.45, 1.664, 1.85)), ("ss", 3, (1.35, 1.577, 1.75)), ("ff", 0, (1.9, 2.1, 2.25))):
    i, vdd = inc(c)
    for v in sys.argv[1:]:
        L = lib(v); res = []
        for vbp in vbps:
            out = f"{HERE}/d1_{c}_{v}.txt"
            deck = f"""* vco duty {c} {v}
{i}
{L}
VDD vdd 0 {vdd}
VVBP vbp 0 {vbp}
IB vdd iref 50u
VB0 b0 0 {vdd if band & 1 else 0}
VB1 b1 0 {vdd if band & 2 else 0}
""" + "\n".join(f"CL{k} p{k} 0 100f" for k in range(8)) + f"""
CLD ck 0 15f
XVCO vbp iref b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck vdd 0 vco_maneatis4
.control
set num_threads=2
tran 5p 50n 40n uic
wrdata {out} v(p0) v(p1) v(p4) v(p5)
meas tran idd avg i(VDD) from=40n to=50n
.endc
.end
"""
            o = ng(deck, f"d1_{c}_{v}"); d = np.loadtxt(out); t = d[:, 0]
            def cr(x, lv, rise):
                k = np.where((x[:-1] < lv) & (x[1:] >= lv))[0] if rise else np.where((x[:-1] > lv) & (x[1:] <= lv))[0]
                return t[k] + (lv - x[k])/(x[k+1] - x[k])*(t[k+1] - t[k])
            P = {0: d[:, 1], 1: d[:, 3], 4: d[:, 5], 5: d[:, 7]}; r0 = cr(P[0], vdd/2, True)
            if len(r0) < 3: res.append(f"VBP {vbp}: no oscillation"); continue
            per = np.diff(r0).mean(); du = []
            for k in (0, 1, 4, 5):
                r = cr(P[k], vdd/2, True); f = cr(P[k], vdd/2, False); du.append((f[f > r[0]][0] - r[0])/per*100)
            ra = cr(P[0], vdd/2, True)[1]; fb = cr(P[5], vdd/2, False); w = fb[fb > ra][0] - ra; w -= per*np.floor(w/per)
            r10 = cr(P[1], 0.1*vdd, True); r90 = cr(P[1], 0.9*vdd, True); tr = (r90[r90 > r10[0]][0] - r10[0])
            res.append(f"VBP {vbp}: {1e-6/per:.0f} MHz, duty P0/P1/P4/P5 {du[0]:.1f}/{du[1]:.1f}/{du[2]:.1f}/{du[3]:.1f} %, window(P0,P5) {w/per*800:.0f} % of nominal, rise {tr*1e12:.0f} ps, I {-g(o,'idd')*1e3:.1f} mA")
        print(f"{c} {v} {VAR[v]}: " + " | ".join(res), flush=True)
