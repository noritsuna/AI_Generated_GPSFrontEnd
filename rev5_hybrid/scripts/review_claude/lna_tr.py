"""LNA bias loop in the extracted LNA: supply ramp (cold start) and a 0.2 V supply step; settling and ringing of I(VDD)"""
import os, re, sys, numpy as np
sys.path.insert(0, os.path.expanduser("~/GPS/rev5_hybrid/scripts/pex_claude"))
import pc
pc.HERE = os.path.dirname(os.path.abspath(__file__))
for c, vdd, temp in (("tt", 3.3, 27), ("ss", 3.0, -40), ("ss", 3.0, 125), ("ff", 3.6, -40), ("ff", 3.6, 125)):
    i, _ = pc.inc(c); i = re.sub(r"\.temp -?\d+", ".temp %d" % temp, i).replace(".option klu", ""); out = os.path.join(pc.HERE, "lnatr.txt")
    deck = f"""* lna loop transient {c} {vdd} {temp}
{i}
{pc.plib(["lna_nc_r5"], noisy=False)}
VDD vdd 0 pwl(0 0 20u {vdd} 80u {vdd} 80.1u {vdd-0.2} 140u {vdd-0.2} 140.1u {vdd})
GB1 vdd ilna value={{47.2u*v(vdd)/{vdd}}}
RS rfin 0 50
XLNA rfin ilna lnap lnan vdd 0 lna_nc_r5
CL1 lnap 0 100f
CL2 lnan 0 100f
.control
set num_threads=2
tran 20n 200u
linearize i(VDD)
wrdata {out} i(VDD)
.endc
.end
"""
    o = pc.ng(deck, "lnatr", 3000); d = np.loadtxt(out); t = d[:, 0]; x = -d[:, 1]*1e3
    def seg(a, b): return x[(t >= a) & (t < b)]
    f1 = seg(70e-6, 80e-6).mean(); s = seg(80.2e-6, 140e-6); f2 = seg(130e-6, 140e-6).mean(); r = seg(140.2e-6, 200e-6); f3 = seg(190e-6, 200e-6).mean()
    ts = t[(t >= 20e-6) & (t < 80e-6)]; xs = seg(20e-6, 80e-6); k = np.where(abs(xs - f1) > 0.02*f1)[0]; tset = (ts[k[-1]] - 20e-6)*1e6 if len(k) else 0.0
    print(f"{c} {vdd} V {temp:4d} C: I(LNA) after start-up {f1:.2f} mA (within 2 % {tset:.1f} us after the ramp), max during start-up {seg(0, 80e-6).max():.2f} mA; "
          f"step -0.2 V: {f2:.2f} mA, undershoot to {s.min():.2f}, overshoot to {s.max():.2f}; step back: {f3:.2f} mA, peak {r.max():.2f} mA", flush=True)
os.remove(os.path.join(pc.HERE, "lnatr.txt"))
