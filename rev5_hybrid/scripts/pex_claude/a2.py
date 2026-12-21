"""ADC adc2b_r5 thresholds seen from the pins (2026-12-11): offset and hysteresis of SIGN, the two MAG thresholds.
Bench: adc2b_r5 (schematic, or the PEX of the cell with `pex`), IREF fed with IB (default 42.7 uA, the current the ADC gets in the
whole macro), clock 16.368 MHz, differential sine of AMP mV peak (default 250) at 3.9 MHz on INP/INN around VCMI (default 2.17 V).
Every decision is read 1 ns before the next rising clock edge and paired with the comparator-plane input at its sampling edge
(the pin voltage through the 4 pF / 100 kohm coupling high-pass).  Thresholds: mid-point between the last sample that gives 0 and
the first that gives 1, separately for a rising and for a falling input (a phase error of the high-pass model moves the two in
opposite directions, so their mean = offset is not affected).
usage: [R5=...] a2.py corner [pex]    env AMP, VCMI, IB, TSTOP (us, default 40)"""
import sys, math
from pc import *
import numpy as np
c = sys.argv[1]; pex = "pex" in sys.argv; i, vdd = inc(c); E = os.environ
AMP = float(E.get("AMP", "250"))*1e-3; VCMI = float(E.get("VCMI", "2.17")); IB = float(E.get("IB", "42.7e-6")); TS = float(E.get("TSTOP", "40"))*1e-6
T = 1/16.368e6; F = 3.9e6; ver = os.path.basename(R5).replace("rev5_hybrid_", "")
L = plib(['adc2b_r5'], noisy=False) if pex else lib(); tag = f"a2_{c}_{ver}_{'pex' if pex else 'sch'}"
deck = f"""* {tag}
{i}
{L}
VDD vdd 0 {vdd}
IB vdd iref {IB}
VCM cm 0 {VCMI}
VD d 0 sin(0 {AMP} {F} 2u)
EP inp cm d 0 0.5
EN inn cm d 0 -0.5
VCK ck 0 pulse(0 {vdd} {T/2} 0.3n 0.3n {T/2-0.3e-9} {T})
XA inp inn ck iref sign mag vdd 0 adc2b_r5
CS sign 0 10f
CM mag 0 10f
.options reltol=1e-4
.save v(sign) v(mag) v(d)
.control
set num_threads=1
tran 100p {TS}
set filetype=ascii
write {tag}.raw
.endc
.end
"""
o = ng(deck, tag, 6000); R = open(os.path.join(HERE, tag + ".raw")).read()
hdr, body = R.split("Values:"); names = [l.split()[1] for l in hdr.split("Variables:\n")[1].strip().splitlines()]
a = np.array([float(x) for x in body.split()]).reshape(-1, len(names) + 1)[:, 1:]; t = a[:, 0]; col = {n: a[:, k] for k, n in enumerate(names)}
fc = 1/(2*math.pi*100e3*4.05e-12); H = (1j*F/fc)/(1 + 1j*F/fc); A = AMP*abs(H); ph = math.atan2(H.imag, H.real)
x = lambda tt: A*np.sin(2*math.pi*F*(tt - 2e-6) + ph); dx = lambda tt: np.cos(2*math.pi*F*(tt - 2e-6) + ph)
ks = np.arange(int(12e-6/T), int(TS/T) - 1); ts = T/2 + ks*T                      # sampling edges after settling
rd = lambda n: np.interp(ts + T - 1e-9, t, col[n]) > vdd/2
S, M = rd("v(sign)"), rd("v(mag)"); xs = x(ts); up = dx(ts) > 0
def thr(dec, sel, lo, hi):
    """threshold inside lo..hi among the samples sel: decisions must go 0 -> 1 with x"""
    m = sel & (xs > lo) & (xs < hi); xv, dv = xs[m], dec[m]; o_ = np.argsort(xv); xv, dv = xv[o_], dv[o_]
    if dv.all() or not dv.any(): return float("nan"), 0
    k0 = np.max(np.where(~dv)[0]); k1 = np.min(np.where(dv)[0]); return (xv[k0] + xv[k1])/2*1e3, abs(xv[k0] - xv[k1])*1e3
pol = 1 if S[xs > 0.8*A].mean() > 0.5 else -1; Sd = S if pol > 0 else ~S
su, eu = thr(Sd, up, -0.1, 0.1); sd, ed = thr(Sd, ~up, -0.1, 0.1)
mpu, _ = thr(M, up, 0.01, A); mpd, _ = thr(M, ~up, 0.01, A); mnu, _ = thr(~M, up, -A, -0.01); mnd, _ = thr(~M, ~up, -A, -0.01)
print(f"{c:5s} {ver} {'pex' if pex else 'sch'}: SIGN threshold rising {su:+.1f} / falling {sd:+.1f} mV -> offset {(su+sd)/2:+.1f} mV, hysteresis {su-sd:+.1f} mV "
      f"(resolution {max(eu, ed):.1f} mV, SIGN {'=' if pol > 0 else 'inverted vs'} INP-INN); MAG thresholds + {mpu:+.1f}/{mpd:+.1f}, - {mnu:+.1f}/{mnd:+.1f} mV "
      f"(rising/falling); duty SIGN {Sd.mean()*100:.1f} %, MAG {M.mean()*100:.1f} %; {len(ks)} samples, input {A*1e3:.0f} mV peak at the comparators", flush=True)
for e in (".spice", ".log", ".raw"):
    if os.path.exists(os.path.join(HERE, tag + e)): os.remove(os.path.join(HERE, tag + e))
