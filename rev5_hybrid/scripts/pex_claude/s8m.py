"""RF front end PEX driven by the VCO PEX (both extracted): conversion gain, image rejection, LO phase spacing.
usage: s8.py corner band vbp"""
# s8m.py: the same with device mismatch (seed = 4th argument); 2026-11-30
import sys
from pc import *
c = sys.argv[1]; band = int(sys.argv[2]); vbp0 = float(sys.argv[3]); seed = int(sys.argv[4]); tag = f"{c}_mm{seed}"; i, vdd = inc(c); F0 = 785.664e6
VCMS = {"tt": 0.786, "ss": 0.793, "ff": 0.781}; FP = {"tt": 13.3e6, "ss": 11.0e6, "ff": 16.0e6}
L = plib(['lna_nc_r5', 'rf_gm', 'pmix_iq', 'tia_if', 'vco_maneatis4'], noisy=False); var = "pexvco"; VAR = {var: ""}
amp = 1e-3; frf = 2*F0 + 4.092e6; T = 1.6e-6; out = os.path.join(HERE, f"s8m_{tag}.txt")
deck = f"""* fe pex + vco pex, mismatch seed {seed}
{i}
.param sw_stat_mismatch=1
.option seed={seed}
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
meas tran tq1 when v(p1)={vdd/2:.3f} rise=1 from=tv1 to={T-1e-9}
meas tran tq2 when v(p2)={vdd/2:.3f} rise=1 from=tv1 to={T-1e-9}
meas tran tq3 when v(p3)={vdd/2:.3f} rise=1 from=tv1 to={T-1e-9}
meas tran iv avg i(VDDV) from={T-0.2e-6} to={T}
linearize v(oip) v(oin) v(oqp) v(oqn)
wrdata {out} v(oip)-v(oin) v(oqp)-v(oqn)
.endc
.end
"""
o = ng(deck, f"s8m_{tag}", 90000)
per = (g(o, "tv2") - g(o, "tv1"))/100; fv = 1/per; fif = frf - 2*fv
d = np.loadtxt(out); t = d[:, 0]; m = t >= t[-1] - round(0.75e-6*abs(fif))/abs(fif); e = np.exp(-2j*np.pi*fif*t[m])
vi = d[m, 1] - d[m, 1].mean(); vq = d[m, 3] - d[m, 3].mean(); z = vi + 1j*vq; cp = abs(np.mean(z*e)); cn = abs(np.mean(z*np.conj(e)))
gm = 20*np.log10(cp/amp); corr = 10*np.log10((1 + (fif/FP[c])**2)/(1 + (4.092e6/FP[c])**2))
print(f"{c} seed {seed}, VBP {vbp0:.4f}: loaded f_VCO {fv/1e6:.2f} MHz, duty {(g(o,'tf1')-g(o,'tv1'))/per*100:.1f} %, "
      f"rise {(g(o,'tb')-g(o,'ta'))*1e12:.0f} ps, fall {(g(o,'td')-g(o,'tc'))*1e12:.0f} ps, I(VDDV) {abs(g(o,'iv'))*1e3:.1f} mA; "
      f"f_IF {fif/1e6:+.2f} MHz: gain {gm:+.2f} dB -> at 4.092 MHz {gm+corr:+.2f} dB, IRR {20*np.log10(cp/cn):.1f} dB", flush=True)
print("   phase error of P1..P3 against P0 (deg): " + " ".join("%+.2f" % ((g(o, "tq%d" % k) - g(o, "tv1"))/per*360 - 45*k) for k in (1, 2, 3)), flush=True)
