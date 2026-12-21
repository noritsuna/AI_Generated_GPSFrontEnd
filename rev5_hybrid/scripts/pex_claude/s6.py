"""RF front end driven by the real VCO (PEX of VCO + LNA + RF gm + mixer + 2 x TIA): conversion gain to the TIA output.
usage: s6.py corner band vbp [tag]"""
import sys
from pc import *
c = sys.argv[1]; band = int(sys.argv[2]); vbp = float(sys.argv[3]); tag = sys.argv[4] if len(sys.argv) > 4 else ""
i, vdd = inc(c); amp = 1e-3; frf = 2*float(sys.argv[5])*1e6 + 4.092e6 if len(sys.argv) > 5 else 2*785.664e6 + 4.092e6; T = 1.6e-6
out = os.path.join(HERE, f"s6_{c}{tag}.txt"); outl = os.path.join(HERE, f"s6lo_{c}{tag}.txt")
deck = f"""* fe + vco pex {c}
{i}
{plib(['vco_maneatis4', 'lna_nc_r5', 'rf_gm', 'pmix_iq', 'tia_if'], noisy=False)}
VDD vdd 0 {vdd}
VDDV vddv 0 {vdd}
VCM vcm 0 {sys.argv[6] if len(sys.argv) > 6 else 1.15}
VVBP vbp 0 {vbp}
VB0 b0 0 {vdd if band & 1 else 0}
VB1 b1 0 {vdd if band & 2 else 0}
IBV vddv ivco 50u
IB1 vdd ilna 50u
IB2 vdd igm 50u
IB3 vdd itiai 50u
IB4 vdd itiaq 50u
CLD ck 0 15f
VRF rf_src 0 sin(0 {2*amp} {frf})
RS rf_src rf_ac 50
CAC rf_ac rfin 100p
XVCO vbp ivco b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck vddv 0 vco_maneatis4
XLNA rfin ilna lnap lnan vdd 0 lna_nc_r5
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
XPMIX gmp gmn p0 p1 p2 p3 p4 p5 p6 p7 mip min mqp mqn vdd 0 pmix_iq
XTIAI mip min itiai vcm oip oin vdd 0 tia_if
XTIAQ mqp mqn itiaq vcm oqp oqn vdd 0 tia_if
.options rshunt=1e12
.control
set num_threads=4
tran 25p {T} uic
meas tran tv1 when v(p0)={vdd/2:.3f} rise=1 from={T-0.2e-6} to={T-1e-9}
meas tran tv2 when v(p0)={vdd/2:.3f} rise=101 from={T-0.2e-6} to={T-1e-9}
meas tran tf1 when v(p0)={vdd/2:.3f} fall=1 from=tv1 to={T-1e-9}
meas tran tr1 trig v(p0) val={0.1*vdd:.3f} rise=1 td={T-5e-9} targ v(p0) val={0.9*vdd:.3f} rise=1 td={T-5e-9}
meas tran p0max max v(p0) from={T-5e-9} to={T}
meas tran p0min min v(p0) from={T-5e-9} to={T}
meas tran iv avg i(VDDV) from={T-0.2e-6} to={T}
let n = length(time)
let k0 = n - 400
wrdata {outl} v(p0)[k0,n-1] v(p1)[k0,n-1] v(p2)[k0,n-1] v(p4)[k0,n-1] time[k0,n-1]
linearize v(oip) v(oin) v(oqp) v(oqn) v(mip) v(min)
wrdata {out} v(oip)-v(oin) v(oqp)-v(oqn) v(oip)+v(oin) v(mip)+v(min)
.endc
.end
"""
o = ng(deck, f"s6_{c}{tag}", 90000)
per = (g(o, "tv2") - g(o, "tv1"))/100; fv = 1/per; fif = frf - 2*fv
d = np.loadtxt(out); t = d[:, 0]; m = t >= t[-1] - round(0.75e-6*abs(fif))/abs(fif); e = np.exp(-2j*np.pi*fif*t[m])
vi = d[m, 1] - d[m, 1].mean(); vq = d[m, 3] - d[m, 3].mean(); z = vi + 1j*vq; cp = abs(np.mean(z*e)); cn = abs(np.mean(z*np.conj(e)))
ph = np.degrees(np.angle(np.mean(vq*e)/np.mean(vi*e)))
print(f"{c}{tag} band {band} VBP {vbp}: loaded f_VCO {fv/1e6:.2f} MHz, duty {(g(o,'tf1')-g(o,'tv1'))/per*100:.1f} %, P0 swing {g(o,'p0min'):.2f}..{g(o,'p0max'):.2f} V, rise 10-90 % {g(o,'tr1')*1e12:.0f} ps, "
      f"I(VDDV) {abs(g(o,'iv'))*1e3:.1f} mA; f_IF {fif/1e6:+.2f} MHz: RFIN -> TIA out {20*np.log10(cp/amp):+.2f} dB, IRR {20*np.log10(cp/cn):.1f} dB, ph(Q-I) {ph:+.1f} deg, "
      f"TIA out CM {d[m,5].mean()/2:.3f} V, in CM {d[m,7].mean()/2:.3f} V", flush=True)
