"""IF block PEX transient: supply ramp from 0 (cold start), 4.092 MHz I/Q tone, minimum gain.
Checks: no oscillation (supply current / output above 30 MHz), output common mode, transient gain and image."""
import sys, os
from pc import *
c = sys.argv[1]; vtn = float(sys.argv[2]); i, vdd = inc(c); a = 1e-3; f0 = 4.092e6
out = f"{HERE}/s3_{c}.txt"
deck = f"""* if pex tran {c}
{i}
{plib(['if_complex_r5'], noisy=False)}
VDD vdd 0 pwl(0 0 2u {vdd})
VCMT vcmt 0 pwl(0 0 2u 1.15)
IB vdd iref pwl(0 0 2u 50u)
VVTN vtn 0 pwl(0 0 2u {vtn})
VIP ip vcmt sin(0 {a/2} {f0})
VIN in vcmt sin(0 {-a/2} {f0})
VQP qp vcmt sin(0 {a/2} {f0} 0 0 -90)
VQN qn vcmt sin(0 {-a/2} {f0} 0 0 -90)
XIF ip in qp qn 0 0 0 0 0 0 iref vtn oip oin oqp oqn vdd 0 if_complex_r5
.control
set num_threads=2
tran 1n 14u
linearize v(oip) v(oin) v(oqp) v(oqn) i(VDD)
wrdata {out} v(oip)-v(oin) v(oqp)-v(oqn) v(oip)+v(oin) i(VDD)
.endc
.end
"""
o = ng(deck, f"s3_{c}", 80000)
d = np.loadtxt(out); t = d[:, 0]; m = t >= t[-1] - 8/f0; e = np.exp(-2j*np.pi*f0*t[m])
z = (d[m, 1] - d[m, 1].mean()) + 1j*(d[m, 3] - d[m, 3].mean()); cp = abs(np.mean(z*e)); cn = abs(np.mean(z*np.conj(e)))
def hf(x):   # content above about 30 MHz: signal minus a 32 ns moving average
    return np.std(x - np.convolve(x, np.ones(32)/32, "same"))
idd = d[m, 7]
print(f"{c}: transient gain (min code) {20*np.log10(cp/a):+.2f} dB, image {20*np.log10(cp/max(cn,1e-12)):.1f} dB, output CM {d[m,5].mean()/2:.3f} V, "
      f"output offset I {d[m,1].mean()*1e3:+.1f} mV Q {d[m,3].mean()*1e3:+.1f} mV, above 30 MHz: output {hf(d[m,1])*1e6:.0f} uV rms, supply current {hf(idd)*1e6:.1f} uA rms "
      f"(I(VDD) {abs(idd.mean())*1e3:.2f} mA)", flush=True)
