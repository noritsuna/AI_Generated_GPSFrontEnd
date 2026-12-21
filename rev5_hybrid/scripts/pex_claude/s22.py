"""rf_gm alone, schematic or extracted (2026-12-08): checks of the common-mode loop fix on the new layout.
The netlists come from $R5 (default ~/GPS/rev5_hybrid = present chip; ~/GPS/rev5_hybrid_gmfix = fixed layout).
usage: s22.py corner rf sch|pex      differential Gm and output noise at 1575.42 MHz (resistors with thermal noise)
       s22.py corner ramp sch|pex    slow supply ramp (RAMPU us, default 500), bias current following the supply"""
import sys
from pc import *
import numpy as np
c, mode, src = sys.argv[1:4]; i, vdd = inc(c); E = os.environ; ver = "fix" if "gmfix" in R5 else "cur"
L = (plib(['rf_gm']) if src == "pex" else re.sub(r"\bppolyf_u_1k\b", "ppolyf_u_1k_n", lib().replace("\n+", " ")))
if mode == "rf":
    tag = f"s22_{c}_rf_{src}_{ver}"
    deck = f"""* {tag}
{i}
{L}
VDD vdd 0 {vdd}
IB2 vdd igm 50u
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
VGMT gm_t 0 0.785
VLP lnap 0 1.9724 ac 0.5
VLN lnan 0 1.8030 ac -0.5
VSP gmp tp 0
VSN gmn tn 0
RGMTP tp gm_t 200
RGMTN tn gm_t 200
.control
ac lin 1 1575.42e6 1575.42e6
print abs(i(vsp)-i(vsn))/2
noise v(tp,tn) VLP lin 1 1575.42e6 1575.42e6
print onoise_spectrum
noise v(tp,tn) VLP lin 1 1571.33e6 1571.33e6
print onoise_spectrum
.endc
.end
"""
    o = ng(deck, tag, 6000); gm = float(re.findall(r"abs\(i\(vsp\)-i\(vsn\)\)/2 = ([-+0-9.eE]+)", o)[0]); n = [float(x) for x in re.findall(r"onoise_spectrum = ([-+0-9.eE]+)", o)]
    # input-referred (differential voltage at the Gm input): output noise / (Gm x 400 ohm)
    print(f"{c:6s} {src} {ver}: Gm(diff) {gm*1e3:.3f} mS, output noise {n[0]*1e9:.3f} nV/rtHz at 1575.42 MHz, {n[1]*1e9:.3f} at 1571.33 MHz (diff, across 2 x 200 ohm; includes the 2 x 200 ohm = {np.sqrt(4*1.380649e-23*(CORN[c][2]+273.15)*400)*1e9:.3f}), input-referred {n[0]/(gm*400)*1e9:.3f} nV/rtHz")
    for x in (tag + ".spice", tag + ".log"):
        if os.path.exists(os.path.join(HERE, x)): os.remove(os.path.join(HERE, x))
elif mode == "ramp":
    RU = float(E.get("RAMPU", "500")); tag = f"s22_{c}_ramp{RU:g}_{src}_{ver}"; out = os.path.join(HERE, tag + ".txt")
    deck = f"""* {tag}
{i}
{L}
VDD vdd 0 pwl(0 0 {RU}u {vdd})
IB2 vdd igm pwl(0 0 {RU*0.3}u 0 {RU}u 50u)
VLP lnap 0 pwl(0 0 {RU}u 1.9724)
VLN lnan 0 pwl(0 0 {RU}u 1.8030)
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
VGMT gm_t 0 pwl(0 0 {RU}u 0.785)
RGMTP gmp gm_t 200
RGMTN gmn gm_t 200
.options reltol=1e-3 rshunt=1e12
.control
set num_threads=1
tran 1n {RU*1.4}u
linearize v(gmp) v(gmn)
wrdata {out} v(gmp) v(gmn)
.endc
.end
"""
    ng(deck, tag, 200000); d = np.loadtxt(out); t = d[:, 0]; x = (d[:, 1] + d[:, 3])/2
    m1 = (t > RU*0.5e-6) & (t <= RU*1e-6); m2 = t > RU*1.2e-6; dx = x[m1] - np.convolve(x, np.ones(201)/201, mode="same")[m1]
    print(f"{tag}: supply ramp {RU:g} us; Gm output common mode: during the ramp (second half) fast component p-p {np.ptp(dx[100:-100])*1e3:.3f} mV; after the ramp mean {x[m2].mean()*1e3:.2f} mV, p-p {np.ptp(x[m2])*1e3:.3f} mV, differential mean {(d[:, 1] - d[:, 3])[m2].mean()*1e3:.3f} mV")
    os.remove(out)
