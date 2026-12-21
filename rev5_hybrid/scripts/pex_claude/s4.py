"""RF front end, PEX of LNA + RF gm + mixer + 2 x TIA (new TIA layout), ideal 8-phase LO: conversion gain to the TIA output"""
import sys
from pc import *
c = sys.argv[1]; i, vdd = inc(c); T = 1/785.664e6; amp = 1e-3
lo = "\n".join(f"VP{k} p{k} 0 pulse(0 {vdd} {k*T/8:.6e} 40p 40p {T/2-40e-12:.6e} {T:.6e})" for k in range(8))
out = os.path.join(HERE, f"s4_{c}.txt")
deck = f"""* fe pex {c}
{i}
{plib(['lna_nc_r5', 'rf_gm', 'pmix_iq', 'tia_if'], noisy=False)}
VDD vdd 0 {vdd}
VCM vcm 0 1.15
IB1 vdd ilna 50u
IB2 vdd igm 50u
IB3 vdd itiai 50u
IB4 vdd itiaq 50u
{lo}
VRF rf_src 0 sin(0 {2*amp} 1575.42e6)
RS rf_src rfin 50
XLNA rfin ilna lnap lnan vdd 0 lna_nc_r5
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
XPMIX gmp gmn p0 p1 p2 p3 p4 p5 p6 p7 mip min mqp mqn vdd 0 pmix_iq
XTIAI mip min itiai vcm oip oin vdd 0 tia_if
XTIAQ mqp mqn itiaq vcm oqp oqn vdd 0 tia_if
RD1 oip 0 1e7
.control
set num_threads=3
tran 50p 1.4u
linearize v(oip) v(oin) v(oqp) v(oqn) v(mip) v(min)
wrdata {out} v(oip)-v(oin) v(oqp)-v(oqn) v(oip)+v(oin) v(mip)+v(min) v(mip)-v(min)
meas tran idd avg i(VDD) from=0.4u to=1.4u
.endc
.end
"""
o = ng(deck, f"s4_{c}", 60000)
d = np.loadtxt(out); t = d[:, 0]; m = t >= t[-1] - 3/4.092e6; tm = t[m]; e = np.exp(-2j*np.pi*4.092e6*tm)
z = d[m, 1] + 1j*d[m, 3]; cp = abs(np.mean(z*e)); cn = abs(np.mean(z*np.conj(e)))
ph = np.degrees(np.angle(np.mean(d[m, 3]*e)/np.mean(d[m, 1]*e))); hf = np.std(d[m, 1] - np.convolve(d[m, 1], np.ones(64)/64, "same"))
print(f"{c}: RFIN -> TIA out {20*np.log10(cp/amp):+.2f} dB, IRR {20*np.log10(cp/cn):.1f} dB, ph(Q-I) {ph:+.1f} deg, TIA output CM {np.mean(d[m,5])/2:.3f} V, "
      f"TIA input CM {np.mean(d[m,7])/2:.3f} V, RF ripple at the TIA output {hf*1e3:.2f} mV rms, I(VDD) {abs(g(o,'idd'))*1e3:.1f} mA", flush=True)
