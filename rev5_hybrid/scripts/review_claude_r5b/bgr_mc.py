"""bgr_bias with device mismatch (2026-11-30): for every seed the DC operating point (as found by .op) and the
start-up transient (supply ramp) -> does the reference always start?  usage: bgr_mc.py corner vdd temp nseed [ramp_s]"""
import os, re, sys
sys.path.insert(0, os.path.expanduser("~/GPS/rev5_hybrid/scripts/pex_claude"))
import pc
pc.HERE = os.path.dirname(os.path.abspath(__file__))
c, vdd, temp, n = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); tr = float(sys.argv[5]) if len(sys.argv) > 5 else 20e-6
i, _ = pc.inc(c); i = re.sub(r"\.temp -?\d+", ".temp %d" % temp, i).replace(".option klu", ""); T = tr*1.5 + float(os.environ.get("TWAIT", "100e-6")); L = pc.lib()
# variants (environment): FIX=1 start-up senses the output voltage VBG_MON instead of the branch current;
#                         VOS=<mV> deterministic input offset of the amplifier (no mismatch), sign: added to the VA input
FIX = os.environ.get("FIX"); VOS = os.environ.get("VOS")
if FIX:
    L, k = re.subn(r"^XMSN_SU st nb_mon VSS VSS", "XMSN_SU st VBG_MON VSS VSS", L, flags=re.M); assert k == 1
if VOS:
    L, k = re.subn(r"^XMO1 oa va ot ", "VOSX vax va %g\nXMO1 oa vax ot " % (float(VOS)*1e-3), L, flags=re.M); assert k == 1
loads = "\n".join(f"XL{k} n{k} n{k} 0 0 nfet_03v3 L=2u W=16u nf=2" for k in range(8))
bad_op = bad_tr = 0; vb = []; ii = []
for seed in range(1, n + 1):
    def deck(src, ctl):
        return f"""* bgr mc {c} {vdd} {temp} seed {seed}
{i}
{"" if VOS else ".param sw_stat_mismatch=1"}
.option seed={seed}
{L}
VDD vdd 0 {src}
{loads}
RV vcm 0 1e9
RM vmon 0 1e9
XB n0 n1 n2 n3 n4 n5 n6 n7 vcm vmon vdd 0 bgr_bias
.control
set num_threads=1
{ctl}
.endc
.end
"""
    o1 = pc.ng(deck(str(vdd), "op\nprint v(vmon) v(vcm) i(VDD)"), f"bgm_{c}_{os.getpid()}", 600)
    o2 = pc.ng(deck(f"pwl(0 0 {tr} {vdd})", f"tran {tr/400} {T}\nmeas tran vbg find v(vmon) at={T*0.999}\nmeas tran idd find i(VDD) at={T*0.999}\nmeas tran vcmf find v(vcm) at={T*0.999}"), f"bgm_{c}_{os.getpid()}", 600)
    vop = pc.g(o1, r"v\(vmon\)"); vtr = pc.g(o2, "vbg"); idd = -pc.g(o2, "idd")
    bad_op += vop < 1.0; bad_tr += not (vtr > 1.0); vb.append(vtr); ii.append(idd)
    print(f"{c} {vdd} V {temp} C seed {seed}: .op VBG {vop:.3f} V; after the ramp ({tr*1e6:g} us) VBG {vtr:.3f} V, VCM_BG {pc.g(o2,'vcmf'):.3f} V, I(VDD) {idd*1e6:.0f} uA", flush=True)
import numpy as np
vb = np.array(vb); ok = vb > 1.0
print(f"SUMMARY {c} {vdd} V {temp} C, ramp {tr*1e6:g} us, {n} seeds: .op below 1.0 V in {bad_op}, transient not started in {bad_tr}; started: VBG mean {vb[ok].mean():.4f} sigma {vb[ok].std(ddof=1)*1e3:.1f} mV, I(VDD) sigma {np.array(ii)[ok].std(ddof=1)/np.array(ii)[ok].mean()*100:.1f} %", flush=True)
