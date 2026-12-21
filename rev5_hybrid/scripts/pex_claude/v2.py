"""VCO PEX: duty of each of the 8 phases and the overlap window of every mixer switch pair (threshold at VDD/2 and at VCM + 1.0 V)"""
import sys
from pc import *
c, band, vbp = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); i, vdd = inc(c); out = f"{HERE}/v2_{c}.txt"
deck = f"""* vco pex phases {c}
{i}
{plib(['vco_maneatis4'], noisy=False)}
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
tran 5p 70n 55n uic
wrdata {out} v(p0) v(p1) v(p2) v(p3) v(p4) v(p5) v(p6) v(p7)
.endc
.end
"""
ng(deck, f"v2_{c}"); d = np.loadtxt(out); t = d[:, 0]; P = [d[:, 2*k+1] for k in range(8)]
def cr(x, lv, rise):
    k = np.where((x[:-1] < lv) & (x[1:] >= lv))[0] if rise else np.where((x[:-1] > lv) & (x[1:] <= lv))[0]
    return t[k] + (lv - x[k])/(x[k+1] - x[k])*(t[k+1] - t[k])
per = np.diff(cr(P[0], vdd/2, True)).mean(); print(f"{c}: f = {1e-6/per:.2f} MHz, period {per*1e12:.0f} ps (window nominal {per/8*1e12:.0f} ps)")
for name, lv in (("VDD/2", vdd/2), ("switch on (0.79 V + 1.0 V)", 1.79)):
    r = [cr(p, lv, True) for p in P]; f = [cr(p, lv, False) for p in P]
    duty = []
    for k in range(8):
        r0 = r[k][0]; f0 = f[k][f[k] > r0][0]; duty.append((f0 - r0)/per*100)
    # mixer pairs: A = Pk, B = Pk+5 -> window from rise of A to fall of B
    win = []
    for k in range(8):
        a, b = k, (k + 5) % 8; ra = r[a][1]; fb = f[b][f[b] > ra][0]; w = (fb - ra); w = w - per*np.floor(w/per); win.append(w*1e12)
    print(f"  level {name}: duty P0..P7 = " + " ".join(f"{x:.1f}" for x in duty) + " %; window of pair (Pk, Pk+5), k=0..7: " + " ".join(f"{x:.0f}" for x in win) + " ps")
