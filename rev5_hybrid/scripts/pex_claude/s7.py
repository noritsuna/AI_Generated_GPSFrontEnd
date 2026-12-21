"""RF front end PEX with an ideal 8-phase LO of given edge time / duty / swing, and TIA input common mode.
usage: s7.py corner tr_ps duty_pct vcm tag"""
import sys
from pc import *
c = sys.argv[1]; tr = float(sys.argv[2])*1e-12; duty = float(sys.argv[3])/100; vcm = float(sys.argv[4]); tag = sys.argv[5]
i, vdd = inc(c); T = 1/785.664e6; amp = 1e-3
# tr is the 10-90 % time: the pulse edge (0-100 %) is tr / 0.8; the 50 % crossings stay duty * T apart
e = tr/0.8
lo = "\n".join(f"VP{k} p{k} 0 pulse(0 {vdd} {k*T/8:.6e} {e:.4e} {e:.4e} {duty*T-e:.6e} {T:.6e})" for k in range(8))
out = os.path.join(HERE, f"s7_{c}{tag}.txt")
deck = f"""* fe pex ideal lo {c} {tag}
{i}
{plib(['lna_nc_r5', 'rf_gm', 'pmix_iq', 'tia_if'], noisy=False)}
VDD vdd 0 {vdd}
VCM vcm 0 {vcm}
IB1 vdd ilna 50u
IB2 vdd igm 50u
IB3 vdd itiai 50u
IB4 vdd itiaq 50u
{lo}
VRF rf_src 0 sin(0 {2*amp} 1575.42e6)
RS rf_src rf_ac 50
CAC rf_ac rfin 100p
XLNA rfin ilna lnap lnan vdd 0 lna_nc_r5
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
XPMIX gmp gmn p0 p1 p2 p3 p4 p5 p6 p7 mip min mqp mqn vdd 0 pmix_iq
XTIAI mip min itiai vcm oip oin vdd 0 tia_if
XTIAQ mqp mqn itiaq vcm oqp oqn vdd 0 tia_if
.control
set num_threads=3
tran 25p 1.4u
linearize v(oip) v(oin) v(oqp) v(oqn) v(mip) v(min)
wrdata {out} v(oip)-v(oin) v(oqp)-v(oqn) v(oip)+v(oin) v(mip)+v(min)
.endc
.end
"""
o = ng(deck, f"s7_{c}{tag}", 90000)
d = np.loadtxt(out); t = d[:, 0]; m = t >= t[-1] - 3/4.092e6; ee = np.exp(-2j*np.pi*4.092e6*t[m])
vi = d[m, 1] - d[m, 1].mean(); vq = d[m, 3] - d[m, 3].mean(); z = vi + 1j*vq; cp = abs(np.mean(z*ee)); cn = abs(np.mean(z*np.conj(ee)))
print(f"{c} ideal LO, edge 10-90 % {tr*1e12:.0f} ps, duty {duty*100:.1f} %, VCM {vcm}: RFIN -> TIA out {20*np.log10(cp/amp):+.2f} dB, IRR {20*np.log10(cp/cn):.1f} dB, "
      f"TIA out CM {d[m,5].mean()/2:.3f} V, in CM {d[m,7].mean()/2:.3f} V", flush=True)
