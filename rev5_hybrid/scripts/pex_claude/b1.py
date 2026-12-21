"""bgr_bias: VCM_BG for a given RVCM length (schematic or PEX).  usage: b1.py [pex] L_um ..."""
import sys
from pc import *
pex = "pex" in sys.argv; Ls = [float(x) for x in sys.argv[1:] if x != "pex"]
for Lr in Ls:
    for c in ("tt", "ss", "ff"):
        i, vdd = inc(c); i = i.replace(".option klu", "") if pex else i; L = plib(['bgr_bias'] if pex else [], noisy=False)
        if not pex:
            L, k = re.subn(r"(^XRVCM VSS VCM_BG VSS ppolyf_u_1k r_width=2u r_length=)\S+", r"\g<1>%gu" % Lr, L, flags=re.M); assert k == 1
        else:
            L = L.replace("pnp_10p00x00p42", "pnp_05p00x05p00")
        res = []
        for vs in (vdd, vdd*0.95):
            deck = f"""* bgr {c}
{i}
{L}
VDD vdd 0 pwl(0 0 20u {vs})
""" + "\n".join(f"V{k} n{k} 0 pwl(0 0 20u 0.9)" for k in range(8)) + f"""
XB n0 n1 n2 n3 n4 n5 n6 n7 vcm vbg vdd 0 bgr_bias
.control
set num_threads=2
tran 10n 60u uic
meas tran vcm find v(vcm) at=59u
meas tran vbg find v(vbg) at=59u
meas tran i0 find i(V0) at=59u
meas tran i2 find i(V2) at=59u
.endc
.end
"""
            o = ng(deck, f"b1_{c}"); res.append((g(o, "vcm"), g(o, "vbg"), g(o, "i0")*1e6, g(o, "i2")*1e6))
        print(f"{'PEX' if pex else 'sch'} RVCM {Lr:g} um {c}: VCM_BG {res[0][0]:.4f} V (VDD -5 %: {res[1][0]:.4f}), VBG_MON {res[0][1]:.4f} V, I_LNA {res[0][2]:.2f} uA, I_TIA {res[0][3]:.2f} uA", flush=True)
