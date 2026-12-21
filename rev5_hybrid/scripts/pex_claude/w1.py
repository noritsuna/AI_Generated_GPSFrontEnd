"""Window comparator on the VCO control voltage (schematic of r2r_buf + vc_win_r5; a DC sweep of the PEX netlists does not converge in reasonable time, inverters as in the top level): the VBP values
at which VC_HI / VC_LO switch (2026-11-30).  usage: w1.py corner"""
import sys
from pc import *
c = sys.argv[1]; i, vdd = inc(c)
deck = f"""* vc window {c}
{i}
{plib([], noisy=False)}
VDD vdd 0 {vdd}
VVBP vbp 0 1
IB1 vdd ivm 50u
IB2 vdd iwin 50u
XVMON vbp ivm vmon vdd 0 r2r_buf
XWIN vmon iwin vchi_v vclo_v vdd 0 vc_win_r5
XC_VCHI vchi_v vchi_c vdd 0 cdm_clamp
XC_VCLO vclo_v vclo_c vdd 0 cdm_clamp
XVH1 vchi_c vchi_b vdd 0 inv_dig
XVH2 vchi_b vc_hi vdd 0 inv_dig
XVL1 vclo_c vclo_b vdd 0 inv_dig
XVL2 vclo_b vc_lo vdd 0 inv_dig
.control
dc VVBP 0.3 {vdd} 0.02
wrdata {HERE}/w1_{c}.txt v(vc_hi) v(vc_lo) v(vmon)
.endc
.end
"""
ng(deck, f"w1_{c}"); d = np.loadtxt(f"{HERE}/w1_{c}.txt"); v = d[:, 0]; hi = d[:, 1] > vdd/2; lo = d[:, 3] > vdd/2
sw = lambda x: [float(v[k+1]) for k in np.flatnonzero(x[:-1] != x[1:])]
print(f"{c} (VDD {vdd}): VC_HI = 1 for VBP " + ("above" if hi[-1] else "below") + f" {sw(hi)} V; VC_LO = 1 for VBP " + ("above" if lo[-1] else "below") + f" {sw(lo)} V; "
      f"VMON - VBP at 1.0 / 1.5 / 2.0 V: " + " / ".join("%+.1f mV" % ((np.interp(x, v, d[:, 5]) - x)*1e3) for x in (1.0, 1.5, 2.0)), flush=True)
