"""Closed-loop PLL, PEX of refbuf_r5 + pll_core_r5 + vco_maneatis4 (cold start from VBP = VDD).  usage: p1.py corner band"""
import sys
from pc import *
c = sys.argv[1]; band = int(sys.argv[2]); i, vdd = inc(c); i = i.replace(".option klu", "")
T = 6e-6
deck = f"""* closed-loop pll pex {c}
{i}
{plib(['refbuf_r5', 'pll_core_r5', 'vco_maneatis4'], noisy=False)}
VDD vdd 0 {vdd}
VDDV vddv 0 {vdd}
VREF ref_src 0 sin(0 0.4 16.368e6)
CREF ref_src ref_in 1n
IB_RB vddv irb 50u
IB_CP vdd icp 50u
IB_VCO vddv ivco 50u
VICP2 icp2 0 0
VB0 b0 0 {vdd if band & 1 else 0}
VB1 b1 0 {vdd if band & 2 else 0}
""" + "\n".join(f"CL{k} p{k} 0 100f" for k in range(8)) + f"""
CLFS fs 0 20f
XRB PORTS_RB refbuf_r5
XPLL PORTS_PLL pll_core_r5
XVCO vbp ivco b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck_div vddv 0 vco_maneatis4
.ic v(vbp)={vdd} v(ref_in)={vdd/2:.3f}
.options reltol=3e-3 rshunt=1e12
.control
set num_threads=4
tran 60p {T} uic
meas tran vbp_1u find v(vbp) at=1u
meas tran vbp_2u find v(vbp) at=2u
meas tran vbp_3u find v(vbp) at=3u
meas tran vbp_4u find v(vbp) at=4u
meas tran vbp_5u find v(vbp) at=5u
meas tran vbp_e find v(vbp) at={T-0.05e-6}
meas tran vbp_pp pp v(vbp) from={T-0.5e-6} to={T}
meas tran tv1 when v(p0)={vdd/2:.3f} rise=1 from={T-0.4e-6} to={T-1e-8}
meas tran tv2 when v(p0)={vdd/2:.3f} rise=201 from={T-0.4e-6} to={T-1e-8}
meas tran tf1 when v(fs)={vdd/2:.3f} rise=1 from={T-0.7e-6} to={T-1e-8}
meas tran tf2 when v(fs)={vdd/2:.3f} rise=6 from={T-0.7e-6} to={T-1e-8}
.endc
.end
"""
t = lib().replace("\n+", " ")
def ports(cell, pm):
    m = re.search(r"^\.subckt %s (.*?)$" % cell, t, re.M); return " ".join(pm[p] for p in m.group(1).split())
deck = deck.replace("PORTS_RB", ports("refbuf_r5", dict(VDD="vddv", VSS="0", IN="ref_in", IREF="irb", OUT="refck")))
deck = deck.replace("PORTS_PLL", ports("pll_core_r5", dict(VDD="vdd", VDDV="vddv", VSS="0", REFCK="refck", LO_CK="ck_div", IREF="icp", ICP2="icp2", VBP="vbp", FS="fs", FB="fb", REFCK_O="refck_o")))
o = ng(deck, f"p1_{c}", 90000); G = lambda k: g(o, k)
fv = 200/(G("tv2") - G("tv1")); ffs = 5/(G("tf2") - G("tf1"))
print(f"{c} band {band}: VBP from {vdd} V: 1u {G('vbp_1u'):.3f} -> 2u {G('vbp_2u'):.3f} -> 3u {G('vbp_3u'):.3f} -> 4u {G('vbp_4u'):.3f} -> 5u {G('vbp_5u'):.3f} -> end {G('vbp_e'):.3f} V "
      f"(ripple {G('vbp_pp')*1e3:.1f} mV pp); f_VCO {fv/1e6:.2f} MHz (target 785.664, {(fv/785.664e6-1)*100:+.3f} %), f_FS {ffs/1e6:.3f} MHz", flush=True)
