"""VCO PEX with device mismatch: spacing of the 8 output phases and their duty, per seed (2026-11-30).  The mixer uses the
phases in pairs (Pk, Pk+5); I and Q are taken 45 deg of the VCO apart, so a spacing error of x deg at the VCO is 2x deg
at the LO frequency.  usage: v4.py corner band vbp nseed"""
import sys
from pc import *
c = sys.argv[1]; band = int(sys.argv[2]); vbp = float(sys.argv[3]); n = int(sys.argv[4]); i, vdd = inc(c); L = plib(['vco_maneatis4'], noisy=False); rows = []
for seed in range(0, n + 1):
    out = f"{HERE}/v4_{c}.txt"
    deck = f"""* vco mismatch {c} seed {seed}
{i}
{('.param sw_stat_mismatch=1' if seed else '')}
.option seed={seed if seed else 1}
{L}
VDD vdd 0 {vdd}
VVBP vbp 0 {vbp}
IB vdd iref 50u
VB0 b0 0 {vdd if band & 1 else 0}
VB1 b1 0 {vdd if band & 2 else 0}
""" + "\n".join(f"CL{k} p{k} 0 15f" for k in range(8)) + f"""
CLD ck 0 15f
XVCO vbp iref b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck vdd 0 vco_maneatis4
.control
set num_threads=2
tran 5p 60n uic
linearize v(p0) v(p1) v(p2) v(p3) v(p4) v(p5) v(p6) v(p7)
wrdata {out} v(p0) v(p1) v(p2) v(p3) v(p4) v(p5) v(p6) v(p7)
.endc
.end
"""
    ng(deck, f"v4_{c}", 3000); d = np.loadtxt(out); t = d[:, 0]; m = t > 40e-9; tt = t[m]
    def edges(x, rise=True):
        y = x > vdd/2; k = np.flatnonzero((~y[:-1] & y[1:]) if rise else (y[:-1] & ~y[1:]))
        return tt[k] + (vdd/2 - x[k])*(tt[k+1] - tt[k])/(x[k+1] - x[k])
    r = [edges(d[m, 2*k+1]) for k in range(8)]; fl = [edges(d[m, 2*k+1], False) for k in range(8)]
    per = np.mean(np.diff(r[0])); ph = []
    for k in range(8):
        dt = np.mean([(x - r[0][np.argmin(abs(r[0] - x))]) for x in r[k][1:-1]]); ph.append(((dt/per*360 - 45*k + 180) % 360) - 180)
    duty = [np.mean([(fl[k][fl[k] > x][0] - x) for x in r[k][:-2]])/per*100 for k in range(8)]
    # I/Q error of the LO: phases (0,2,4,6) make I, (1,3,5,7) make Q at twice the VCO frequency: mean spacing error of the odd against the even set
    iq = (np.mean([ph[k] for k in (1, 3, 5, 7)]) - np.mean([ph[k] for k in (0, 2, 4, 6)]))*2
    rows.append((1e-6/per, max(abs(np.array(ph))), iq, max(duty) - min(duty)))
    print(f"{c} seed {seed}: f {1e-6/per:.1f} MHz, phase error P1..P7 against P0 " + " ".join("%+.2f" % x for x in ph[1:]) + f" deg (VCO), I/Q error at the LO {iq:+.2f} deg, duty " + " ".join("%.1f" % x for x in duty) + " %", flush=True)
a = np.array(rows[1:])
print(f"SUMMARY {c} band {band}: f sigma {a[:,0].std(ddof=1):.1f} MHz, largest phase error mean {a[:,1].mean():.2f} max {a[:,1].max():.2f} deg (VCO), I/Q error at the LO sigma {a[:,2].std(ddof=1):.2f} deg (nominal {rows[0][2]:+.2f}), duty spread max {a[:,3].max():.1f} %", flush=True)
