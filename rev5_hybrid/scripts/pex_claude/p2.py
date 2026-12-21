"""Divider check: PLL core + VCO PEX with VBP forced: does FS = f_VCO / 48 hold?  usage: p2.py corner band new|old vbp..."""
import sys, pc
from pc import *
c = sys.argv[1]; band = int(sys.argv[2]); which = sys.argv[3]
if which == "old": pc.MAG = HERE + "/oldmag"
i, vdd = inc(c); i = i.replace(".option klu", ""); t = lib().replace("\n+", " ")
def ports(cell, pm):
    m = re.search(r"^\.subckt %s (.*?)$" % cell, t, re.M); return " ".join(pm[p] for p in m.group(1).split())
L = plib(['refbuf_r5', 'pll_core_r5', 'vco_maneatis4'], noisy=False)
for vbp in [float(x) for x in sys.argv[4:]]:
    T = 0.9e-6; out = f"{HERE}/p2_{c}_{which}.txt"
    deck = f"""* divider check {c} {which}
{i}
{L}
VDD vdd 0 {vdd}
VDDV vddv 0 {vdd}
VREF ref_src 0 sin(0 0.4 16.368e6)
CREF ref_src ref_in 1n
IB_RB vddv irb 50u
IB_CP vdd icp 50u
IB_VCO vddv ivco 50u
VICP2 icp2 0 0
VB0 b0 0 {vdd if band & 1 else 0}
VB1 b1 0 {vdd if band & 2 else 0}
VFORCE vbp 0 {vbp}
""" + "\n".join(f"CL{k} p{k} 0 100f" for k in range(8)) + f"""
CLFS fs 0 20f
XRB {ports("refbuf_r5", dict(VDD="vddv", VSS="0", IN="ref_in", IREF="irb", OUT="refck"))} refbuf_r5
XPLL {ports("pll_core_r5", dict(VDD="vdd", VDDV="vddv", VSS="0", REFCK="refck", LO_CK="ck_div", IREF="icp", ICP2="icp2", VBP="vbp", FS="fs", FB="fb", REFCK_O="refck_o"))} pll_core_r5
XVCO vbp ivco b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck_div vddv 0 vco_maneatis4
.ic v(ref_in)={vdd/2:.3f}
.options reltol=3e-3 rshunt=1e12
.control
set num_threads=2
tran 40p {T} uic
linearize v(p0) v(fs) v(ck_div)
wrdata {out} v(p0) v(fs) v(ck_div)
.endc
.end
"""
    ng(deck, f"p2_{c}_{which}", 90000); d = np.loadtxt(out); tt = d[:, 0]; m = tt > 0.3e-6
    def freq(x):
        x = x[m]; k = np.where((x[:-1] < vdd/2) & (x[1:] >= vdd/2))[0]; tc = tt[m][k] + (vdd/2 - x[k])/(x[k+1] - x[k])*(tt[m][k+1] - tt[m][k])
        return (len(tc) - 1)/(tc[-1] - tc[0]) if len(tc) > 2 else float("nan")
    fv, ffs = freq(d[:, 1]), freq(d[:, 3]); ck = d[m, 5]
    print(f"{c} {which} VBP {vbp}: f_VCO {fv/1e6:.1f} MHz, f_FS {ffs/1e6:.3f} MHz, ratio {fv/ffs:.2f} (48 expected), CK_DIV swing {ck.min():.2f}..{ck.max():.2f} V, high {np.mean(ck > vdd/2)*100:.0f} %", flush=True)
