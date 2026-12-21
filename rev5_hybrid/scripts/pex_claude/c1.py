"""Comparator sa_comp_r5 (2026-12-11): does the decision depend on the previous decision (hysteresis)?
The StrongARM outputs op/on drive the NAND SR latch directly in rev5_hybrid_gmfix and through two inverters each in
rev5_hybrid_r5b.  Bench: one sa_comp_r5 (schematic, or the PEX of sa_comp_r5 with `pex`), REFP = REFN = input common mode
(the SIGN comparator of adc2b_r5), tail bias from a diode-connected 16u/2u NMOS with IB (default 42.7 uA, the current the
ADC gets in the whole macro), clock 16.368 MHz.  The input is +PRE mV (or -PRE mV) for 4 clock periods, then x mV for 4
periods; the decision is read at the end.  The threshold after a 1 and after a 0 is found by bisection (0.5 mV).
usage: [R5=...] c1.py corner [pex]      env VCM (default 1.18 V = tap thm of the ladder), PRE (default 200 mV), IB"""
import sys
from pc import *
c = sys.argv[1]; pex = "pex" in sys.argv; i, vdd = inc(c); E = os.environ
VCM = float(E.get("VCM", "1.18")); PRE = float(E.get("PRE", "200"))*1e-3; IB = float(E.get("IB", "42.7e-6")); T = 1/16.368e6
ver = os.path.basename(R5).replace("rev5_hybrid_", ""); L = plib(['sa_comp_r5'], noisy=False) if pex else lib()
def run(pre, x):
    tag = f"c1_{c}_{ver}_{'pex' if pex else 'sch'}_{os.getpid()}"
    deck = f"""* {tag}
{i}
{L}
VDD vdd 0 {vdd}
IB vdd nb {IB}
XMB nb nb 0 0 nfet_03v3 L=2u W=16u nf=2 m=1
VCM cm 0 {VCM}
VD d 0 pwl(0 {pre} {4*T} {pre} {4*T+1e-9} {x})
EP inp cm d 0 0.5
EN inn cm d 0 -0.5
VCK ck 0 pulse(0 {vdd} {T/2} 0.3n 0.3n {T/2-0.3e-9} {T})
XC inp inn cm cm ck nb q qb vdd 0 sa_comp_r5
CQ q 0 5f
CQB qb 0 5f
.options reltol=1e-4
.control
set num_threads=1
tran 20p {8.4*T}
meas tran q1 find v(q) at={3.9*T}
meas tran q2 find v(q) at={8.3*T}
.endc
.end
"""
    o = ng(deck, tag, 600); g = lambda k: float(re.findall(rf"^{k}\s*=\s*([-+0-9.eE]+)", o, flags=re.M)[-1])
    for e in (".spice", ".log"):
        if os.path.exists(os.path.join(HERE, tag + e)): os.remove(os.path.join(HERE, tag + e))
    return g("q1") > vdd/2, g("q2") > vdd/2
res = {}
for pre in (PRE, -PRE):
    q1, _ = run(pre, pre); assert q1 == (pre > 0), ("the comparator does not follow the pre-set input", pre, q1)
    lo, hi = -0.15, 0.15; assert not run(pre, lo)[1] and run(pre, hi)[1], "no decision change within +-150 mV"
    while hi - lo > 0.5e-3:
        m = (lo + hi)/2
        if run(pre, m)[1]: hi = m
        else: lo = m
    res[pre] = (lo + hi)/2
print(f"{c:5s} {ver} {'pex' if pex else 'sch'}: threshold after a 1 {res[PRE]*1e3:+.2f} mV, after a 0 {res[-PRE]*1e3:+.2f} mV -> hysteresis (difference) {(res[-PRE]-res[PRE])*1e3:.2f} mV; VCM {VCM} V, tail bias {IB*1e6:.1f} uA")
