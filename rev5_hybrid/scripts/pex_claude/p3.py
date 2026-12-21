"""Automatic band selection, step by step in the analog domain (2026-11-30).
Closed-loop PLL (PEX of refbuf_r5 + pll_core_r5 + vco_maneatis4) with the control-voltage monitor and the window
comparator (PEX of r2r_buf + vc_win_r5, clamps and inverters as in the top level).  For one corner the band logic of
chip_core.sv is applied between the runs: start in band 0 with VBP = VDD (cold); after each run VC_HI / VC_LO at the end
decide the next band (VC_HI -> band + 1, in band 3 ICP2 = 1; VC_LO -> band - 1); the next run starts from the VBP the
previous one ended with.  The 1 ms tick of the chip is replaced by "run until settled" (T per step).
usage: p3.py corner [T_us]"""
import sys
from pc import *
c = sys.argv[1]; T = float(sys.argv[2])*1e-6 if len(sys.argv) > 2 else 8e-6; i, vdd = inc(c); i = i.replace(".option klu", "")
L = plib(['refbuf_r5', 'pll_core_r5', 'vco_maneatis4', 'r2r_buf', 'vc_win_r5'], noisy=False); t = lib().replace("\n+", " ")
def ports(cell, pm):
    m = re.search(r"^\.subckt %s (.*?)$" % cell, t, re.M); return " ".join(pm[p] for p in m.group(1).split())
def run(band, icp2, vbp0, step):
    tag = f"p3_{c}_{step}" + os.environ.get("TAG", ""); out = f"{HERE}/{tag}.txt"
    deck = f"""* band selection step {step}: {c} band {band} icp2 {icp2}
{i}
{L}
VDD vdd 0 {vdd}
VDDV vddv 0 {vdd}
VREF ref_src 0 sin(0 0.4 16.368e6)
CREF ref_src ref_in 1n
IB_RB vddv irb 50u
IB_CP vdd icp 50u
IB_VCO vddv ivco 50u
IB_VM vddv ivm 50u
IB_WIN vddv iwin 50u
VICP2 icp2 0 {vdd if icp2 else 0}
VB0 b0 0 {vdd if band & 1 else 0}
VB1 b1 0 {vdd if band & 2 else 0}
""" + "\n".join(f"CL{k} p{k} 0 100f" for k in range(8)) + f"""
CLFS fs 0 20f
XRB {ports("refbuf_r5", dict(VDD="vddv", VSS="0", IN="ref_in", IREF="irb", OUT="refck"))} refbuf_r5
XPLL {ports("pll_core_r5", dict(VDD="vdd", VDDV="vddv", VSS="0", REFCK="refck", LO_CK="ck_div", IREF="icp", ICP2="icp2", VBP="vbp", FS="fs", FB="fb", REFCK_O="refck_o"))} pll_core_r5
XVCO vbp ivco b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck_div vddv 0 vco_maneatis4
XVMON vbp ivm vmon vddv 0 r2r_buf
RMON vmon vctrl 10k
CMON vctrl 0 10p
XWIN vmon iwin vchi_v vclo_v vddv 0 vc_win_r5
XC_VCHI vchi_v vchi_c vdd 0 cdm_clamp
XC_VCLO vclo_v vclo_c vdd 0 cdm_clamp
XVH1 vchi_c vchi_b vdd 0 inv_dig
XVH2 vchi_b vc_hi vdd 0 inv_dig
XVL1 vclo_c vclo_b vdd 0 inv_dig
XVL2 vclo_b vc_lo vdd 0 inv_dig
.ic v(vbp)={vbp0} v(ref_in)={vdd/2:.3f}
.options reltol=3e-3 rshunt=1e12
.save v(vbp) v(vmon) v(vc_hi) v(vc_lo) v(p0) v(fs)
.control
set num_threads=4
tran 60p {T} uic
meas tran tv1 when v(p0)={vdd/2:.3f} rise=1 from={T-0.4e-6} to={T-1e-8}
meas tran tv2 when v(p0)={vdd/2:.3f} rise=201 from={T-0.4e-6} to={T-1e-8}
meas tran vbp_pp pp v(vbp) from={T-0.5e-6} to={T}
linearize v(vbp) v(vmon) v(vc_hi) v(vc_lo)
wrdata {out} v(vbp) v(vmon) v(vc_hi) v(vc_lo)
.endc
.end
"""
    o = ng(deck, tag, 200000); d = np.loadtxt(out); tt = d[:, 0]; m = tt > T - 0.5e-6
    fv = 200/(g(o, "tv2") - g(o, "tv1"))/1e6
    hi = d[m, 5].mean() > vdd/2; lo = d[m, 7].mean() > vdd/2; vend = float(d[m, 1].mean())
    tr = " ".join(f"{k}u {np.interp(k*1e-6, tt, d[:, 1]):.3f}" for k in range(1, int(T*1e6) + 1))
    # last time one of the flags changed
    x = (d[:, 5] > vdd/2).astype(int)*2 + (d[:, 7] > vdd/2).astype(int); ch = np.flatnonzero(x[1:] != x[:-1]); tch = tt[ch[-1]]*1e6 if len(ch) else 0
    print(f"{c} step {step}: band {band}{' ICP2' if icp2 else ''}, start VBP {vbp0:.3f} V -> VBP {tr} V; end {vend:.3f} V (ripple {g(o,'vbp_pp')*1e3:.1f} mV pp), "
          f"f_VCO {fv:.2f} MHz ({(fv/785.664-1)*100:+.3f} %), VMON {d[m,3].mean():.3f} V, VC_HI {int(hi)} VC_LO {int(lo)} (last change of the flags at {tch:.2f} us)", flush=True)
    return vend, hi, lo, fv
band, icp2, vbp = int(os.environ.get("BAND0", "0")), 0, vdd       # BAND0: start band (single long run of one band with TAG)
for step in range(6):
    vbp, hi, lo, fv = run(band, icp2, vbp, step)
    if hi and not lo:
        if band < 3: band += 1
        elif not icp2: icp2 = 1
        else: print(f"{c}: VC_HI in band 3 with ICP2: no further step", flush=True); break
    elif lo and not hi:
        if band > 0: band -= 1
        else: print(f"{c}: VC_LO in band 0: no further step (the loop stays where it is)", flush=True); break
    else:
        print(f"{c}: settled in band {band}{' ICP2' if icp2 else ''}: f_VCO {fv:.2f} MHz, VBP {vbp:.3f} V, inside the window", flush=True); break
