"""RF front end + VCO + IF block (all PEX) with the shared TIA common-mode reference VCM_BG modelled as on the chip
(48 uA into 16.7 kohm // 1.25 pF) and the top-level wiring capacitances around it.  Checks the feedback path
ADC input line -> VCM_BG -> TIA (2026-12-01).  usage: s8l.py corner band vbp gain(min|max) cc(0|1) amp_uV [T_us]"""
import sys
from pc import *
c = sys.argv[1]; band = int(sys.argv[2]); vbp0 = float(sys.argv[3]); gn = sys.argv[4]; cc = int(sys.argv[5]); ampuv = float(sys.argv[6]); case = "lo"; tag = f"{c}_l{gn}{cc}_{ampuv:g}"; i, vdd = inc(c); F0 = 785.664e6
VCMS = {"tt": 0.786, "ss": 0.793, "ff": 0.781}; FP = {"tt": 13.3e6, "ss": 11.0e6, "ff": 16.0e6}
L = plib(['lna_nc_r5', 'rf_gm', 'pmix_iq', 'tia_if', 'vco_maneatis4', 'if_complex_r5'], noisy=False); var = "pexvco"; VAR = {var: ""}
import json
W = json.load(open(R5 + "/layout/mag/top_wires.json")); ext = []
if case in ("lo", "both"):
    for k in range(8):
        a = f"p{k}"; ext.append(f"CG{k} {a} 0 {W[a]['c']*1e15:.3f}f")
        for b, v in W[a]["cc"].items():
            if b in [f"p{j}" for j in range(8)] and a < b: ext.append(f"CC{a}{b} {a} {b} {v*1e15:.3f}f")
if case in ("mix", "both"):
    for a, n in (("mix_ip", "mip"), ("mix_in", "min"), ("mix_qp", "mqp"), ("mix_qn", "mqn")): ext.append(f"CGM{n} {n} 0 {W[a]['c']*1e15:.3f}f")
for a, n in (("tia_ip", "oip"), ("tia_in", "oin"), ("tia_qp", "oqp"), ("tia_qn", "oqn"), ("aip", "aip"), ("ain", "ain"), ("aqp", "aqp"), ("aqn", "aqn")):
    ext.append(f"CGT{n} {n} 0 {W[a]['c']*1e15:.3f}f")
ext += ["CTI oip oin 38.7f", "CTQ oqp oqn 39.4f", "CAI aip ain 9.2f", "CAQ aqp aqn 1.9f", "CLI1 aip 0 30f", "CLI2 ain 0 30f", "CLQ1 aqp 0 30f", "CLQ2 aqn 0 30f"]
if cc: ext += ["CFB ain vcm 19.406f", "CFB2 oin vcm 4.305f"]
WIRES = "\n".join(ext)
amp = ampuv*1e-6; frf = 2*F0 + 4.092e6; T = (float(sys.argv[7]) if len(sys.argv) > 7 else 4.0)*1e-6; out = os.path.join(HERE, f"s8_{tag}.txt")
deck = f"""* fe pex + vco sch {tag}
{i}
{L}
VDD vdd 0 {vdd}
VDDV vddv 0 {vdd}
IVCM vdd vcm {VCMS[c]/16.7e3*1e6:.3f}u
RVCM vcm 0 16.7k
CVCM vcm 0 {1.25+0.1357:.4f}p
IB5 vdd ivga 50u
VVTN vtn 0 {dict(tt=1.048, ss=1.184, ff=0.874)[c]}
VG g 0 {vdd if gn == 'max' else 0}
VVBP vbp 0 {vbp0}
VB0 b0 0 {vdd if band & 1 else 0}
VB1 b1 0 {vdd if band & 2 else 0}
IBV vddv ivco 50u
IB1 vdd ilna 50u
IB2 vdd igm 50u
IB3 vdd itiai 50u
IB4 vdd itiaq 50u
CLD ck 0 15f
""" + WIRES + f"""
VRF rf_src 0 sin(0 {2*amp} {frf})
RS rf_src rf_ac 50
CAC rf_ac rfin 100p
XVCO vbp ivco b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck vddv 0 vco_maneatis4
XLNA rfin ilna lnap lnan vdd 0 lna_nc_r5
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
XPMIX gmp gmn p0 p1 p2 p3 p4 p5 p6 p7 mip min mqp mqn vdd 0 pmix_iq
XTIAI mip min itiai vcm oip oin vdd 0 tia_if
XTIAQ mqp mqn itiaq vcm oqp oqn vdd 0 tia_if
XIF oip oin oqp oqn g g g g g g ivga vtn aip ain aqp aqn vdd 0 if_complex_r5
.ic v(vcm)={VCMS[c]}
.options rshunt=1e12
.control
set num_threads=3
tran 25p {T} uic
meas tran tv1 when v(p0)={vdd/2:.3f} rise=1 from={T-0.2e-6} to={T-1e-9}
meas tran tv2 when v(p0)={vdd/2:.3f} rise=101 from={T-0.2e-6} to={T-1e-9}
meas tran tf1 when v(p0)={vdd/2:.3f} fall=1 from=tv1 to={T-1e-9}
meas tran ta when v(p0)={0.1*vdd:.3f} rise=1 from={T-20e-9} to={T-1e-9}
meas tran tb when v(p0)={0.9*vdd:.3f} rise=1 from=ta to={T-1e-9}
meas tran tc when v(p0)={0.9*vdd:.3f} fall=1 from=tb to={T-1e-9}
meas tran td when v(p0)={0.1*vdd:.3f} fall=1 from=tc to={T-1e-9}
meas tran tq1 when v(p1)={vdd/2:.3f} rise=1 from=tv1 to={T-1e-9}
meas tran tq2 when v(p2)={vdd/2:.3f} rise=1 from=tv1 to={T-1e-9}
meas tran tq3 when v(p3)={vdd/2:.3f} rise=1 from=tv1 to={T-1e-9}
meas tran iv avg i(VDDV) from={T-0.2e-6} to={T}
linearize v(oip) v(oin) v(oqp) v(oqn) v(aip) v(ain) v(aqp) v(aqn) v(vcm)
wrdata {out} v(oip)-v(oin) v(oqp)-v(oqn) v(aip)-v(ain) v(aqp)-v(aqn) v(vcm) v(ain)
.endc
.end
"""
o = ng(deck, f"s8_{tag}", 90000)
open(os.path.join(HERE, f"s8_{tag}.meas"), "w").write(o)
print("done", tag, flush=True)
