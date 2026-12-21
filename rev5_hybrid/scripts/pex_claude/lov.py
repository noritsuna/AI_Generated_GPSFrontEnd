"""LO buffer trial: VCO (schematic, last buffer stage scaled) driving the RF front end PEX.
usage: lo.py corner band k_last k_prev [vbp]     (without vbp: find VBP for 785.664 MHz with a 110 fF load per phase)"""
import sys
from pc import *
c = sys.argv[1]; band = int(sys.argv[2]); var = sys.argv[3]; vbp0 = float(sys.argv[4]) if len(sys.argv) > 4 else None
VAR = {"base": (6, 12, 6, 12), "A": (6, 12, 4, 18), "B": (9, 8, 4, 18), "C": (8, 9, 4.5, 16), "D": (10, 7, 3.5, 20)}
k3 = k2 = var; tag = f"{c}_{var}"; i, vdd = inc(c); F0 = 785.664e6
VCMS = {"tt": 0.786, "ss": 0.793, "ff": 0.781}; FP = {"tt": 13.3e6, "ss": 11.0e6, "ff": 16.0e6}
def libmod():
    t = plib(['lna_nc_r5', 'rf_gm', 'pmix_iq', 'tia_if'], noisy=False)
    inv = lambda n, wn, wp: f".subckt {n} A Y VDD VSS\nXMN Y A VSS VSS nfet_03v3 L=0.28u W={wn:g}u nf=2 m=1\nXMP Y A VDD VDD pfet_03v3 L=0.28u W={wp:g}u nf=4 m=1\n.ends\n"
    m = re.search(r"^\.subckt lo_diff2se .*?^\.ends", t, re.M | re.S); b = m.group(0)
    for n in ("XIP3", "XIN3"):
        b, q = re.subn(r"(^%s .* )inv_lo2$" % n, r"\g<1>inv_lo_k3", b, flags=re.M); assert q == 1
    for n in ("XIP2", "XIN2"):
        b, q = re.subn(r"(^%s .* )inv_lo2$" % n, r"\g<1>inv_lo_k2", b, flags=re.M); assert q == 1
    n2, p2, n3, p3 = VAR[var]
    return t.replace(m.group(0), b) + "\n" + inv("inv_lo_k2", n2, p2) + inv("inv_lo_k3", n3, p3)
L = libmod()
def fvco(vbp):
    deck = f"""* vco sch {tag}
{i}
{L}
VDD vdd 0 {vdd}
VVBP vbp 0 {vbp:.4f}
IB vdd iref 50u
VB0 b0 0 {vdd if band & 1 else 0}
VB1 b1 0 {vdd if band & 2 else 0}
""" + "\n".join(f"CL{k} p{k} 0 110f" for k in range(8)) + f"""
CLD ck 0 15f
XVCO vbp iref b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck vdd 0 vco_maneatis4
.control
set num_threads=2
tran 15p 60n uic
meas tran t1 when v(p0)={vdd/2:.3f} rise=1 from=40n to=59n
meas tran t2 when v(p0)={vdd/2:.3f} rise=6 from=40n to=59n
meas tran idd avg i(VDD) from=40n to=59n
.endc
.end
"""
    o = ng(deck, f"lov_{tag}"); return 5/(g(o, "t2") - g(o, "t1")), -g(o, "idd")*1e3
if vbp0 is None:
    a, b = {"tt": (1.2, 1.7), "ss": (0.95, 1.4), "ff": (1.7, 2.2)}[c]; fa, _ = fvco(a); fb, _ = fvco(b)
    for it in range(5):
        v = a + (F0 - fa)*(b - a)/(fb - fa); f, idd = fvco(v)
        if abs(f - F0) < 0.3e6: break
        if (f - F0)*(fa - F0) > 0: a, fa = v, f
        else: b, fb = v, f
    print(f"VBP {tag}: {v:.4f} V -> {f/1e6:.2f} MHz, I(VCO) {idd:.1f} mA", flush=True); vbp0 = v
amp = 1e-3; frf = 2*F0 + 4.092e6; T = 1.6e-6; out = os.path.join(HERE, f"lo_{tag}.txt")
deck = f"""* fe pex + vco sch {tag}
{i}
{L}
VDD vdd 0 {vdd}
VDDV vddv 0 {vdd}
VCM vcm 0 {VCMS[c]}
VVBP vbp 0 {vbp0}
VB0 b0 0 {vdd if band & 1 else 0}
VB1 b1 0 {vdd if band & 2 else 0}
IBV vddv ivco 50u
IB1 vdd ilna 50u
IB2 vdd igm 50u
IB3 vdd itiai 50u
IB4 vdd itiaq 50u
CLD ck 0 15f
""" + "\n".join(f"RW{k} q{k} p{k} 50\nCW{k} p{k} 0 10f" for k in range(8)) + f"""
VRF rf_src 0 sin(0 {2*amp} {frf})
RS rf_src rf_ac 50
CAC rf_ac rfin 100p
XVCO vbp ivco b0 b1 q0 q1 q2 q3 q4 q5 q6 q7 ck vddv 0 vco_maneatis4
XLNA rfin ilna lnap lnan vdd 0 lna_nc_r5
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
XPMIX gmp gmn p0 p1 p2 p3 p4 p5 p6 p7 mip min mqp mqn vdd 0 pmix_iq
XTIAI mip min itiai vcm oip oin vdd 0 tia_if
XTIAQ mqp mqn itiaq vcm oqp oqn vdd 0 tia_if
.options rshunt=1e12
.control
set num_threads=3
tran 25p {T} uic
meas tran tv1 when v(p0)={vdd/2:.3f} rise=1 from={T-0.2e-6} to={T-1e-9}
meas tran tv2 when v(p0)={vdd/2:.3f} rise=101 from={T-0.2e-6} to={T-1e-9}
meas tran tf1 when v(p0)={vdd/2:.3f} fall=1 from=tv1 to={T-1e-9}
meas tran ta when v(p0)={0.1*vdd:.3f} rise=1 from={T-20e-9} to={T-1e-9}
meas tran tb when v(p0)={0.9*vdd:.3f} rise=1 from=ta to={T-1e-9}
meas tran tc when v(p0)={0.9*vdd:.3f} fall=1 from=tb to={T-1e-9}
meas tran td when v(p0)={0.1*vdd:.3f} fall=1 from=tc to={T-1e-9}
meas tran iv avg i(VDDV) from={T-0.2e-6} to={T}
linearize v(oip) v(oin) v(oqp) v(oqn)
wrdata {out} v(oip)-v(oin) v(oqp)-v(oqn)
.endc
.end
"""
o = ng(deck, f"lo_{tag}", 90000)
per = (g(o, "tv2") - g(o, "tv1"))/100; fv = 1/per; fif = frf - 2*fv
d = np.loadtxt(out); t = d[:, 0]; m = t >= t[-1] - round(0.75e-6*abs(fif))/abs(fif); e = np.exp(-2j*np.pi*fif*t[m])
vi = d[m, 1] - d[m, 1].mean(); vq = d[m, 3] - d[m, 3].mean(); z = vi + 1j*vq; cp = abs(np.mean(z*e)); cn = abs(np.mean(z*np.conj(e)))
gm = 20*np.log10(cp/amp); corr = 10*np.log10((1 + (fif/FP[c])**2)/(1 + (4.092e6/FP[c])**2))
print(f"{c} buffer {var} {VAR[var]}, VBP {vbp0:.4f}: loaded f_VCO {fv/1e6:.2f} MHz, duty {(g(o,'tf1')-g(o,'tv1'))/per*100:.1f} %, "
      f"rise {(g(o,'tb')-g(o,'ta'))*1e12:.0f} ps, fall {(g(o,'td')-g(o,'tc'))*1e12:.0f} ps, I(VDDV) {abs(g(o,'iv'))*1e3:.1f} mA; "
      f"f_IF {fif/1e6:+.2f} MHz: gain {gm:+.2f} dB -> at 4.092 MHz {gm+corr:+.2f} dB, IRR {20*np.log10(cp/cn):.1f} dB", flush=True)
