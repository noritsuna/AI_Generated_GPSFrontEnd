"""RF front end PEX driven by the VCO PEX (both extracted): conversion gain, image rejection, LO phase spacing.
FF gain question (2026-12-03): same bench with the board-side parasitics of the whole-macro run switched on one by one.
usage: s8ff.py corner band vbp flags   (flags: letters of  n = none, l = wiring capacitance on the LO phases, r = RFIN bond wire 1.5 nH + pad 0.33 pF,
 s = supply bond wires VDD/VDDV 1.5 nH, VSS 0.5 nH + 10 pF on chip)"""
import sys
from pc import *
c = sys.argv[1]; band = int(sys.argv[2]); vbp0 = float(sys.argv[3]); fl = sys.argv[4]; case = "lo" if "l" in fl else "none"; tag = f"{c}_f{fl}"; i, vdd = inc(c); F0 = 785.664e6
VCMS = {"tt": 0.786, "ss": 0.793, "ff": 0.781}; FP = {"tt": 13.3e6, "ss": 11.0e6, "ff": 16.0e6}
L = plib(['lna_nc_r5', 'rf_gm', 'pmix_iq', 'tia_if', 'vco_maneatis4'], noisy=False); var = "pexvco"; VAR = {var: ""}
import json
W = json.load(open(R5 + "/layout/mag/top_wires.json")); ext = []
if case in ("lo", "both"):
    for k in range(8):
        a = f"p{k}"; ext.append(f"CG{k} {a} vss {W[a]['c']*1e15:.3f}f")
        for b, v in W[a]["cc"].items():
            if b in [f"p{j}" for j in range(8)] and a < b: ext.append(f"CC{a}{b} {a} {b} {v*1e15:.3f}f")
if case in ("mix", "both"):
    for a, n in (("mix_ip", "mip"), ("mix_in", "min"), ("mix_qp", "mqp"), ("mix_qn", "mqn")): ext.append(f"CGM{n} {n} vss {W[a]['c']*1e15:.3f}f")
WIRES = "\n".join(ext)
amp = 50e-6; frf = 2*F0 + 4.092e6; T = 3.0e-6; out = os.path.join(HERE, f"s8_{tag}.txt")
SUP = (f"VDD vdd_e 0 {vdd}\nLBA vdd_e vdd_b 1.5n\nRBA vdd_b vdd 0.1\nVDDV vddv_e 0 {vdd}\nLBV vddv_e vddv_b 1.5n\nRBV vddv_b vddv 0.1\nLBS vss vss_b 0.5n\nRBS vss_b 0 0.0333\nCPA vdd vss 10p\nCPV vddv vss 10p"
       if "s" in fl else f"VDD vdd 0 {vdd}\nVDDV vddv 0 {vdd}\nVVSS vss 0 0")
RFN = "CAC rf_ac rf_b 100p\nLBR rf_b rfin 1.5n\nCPR rfin vss 0.33p" if "r" in fl else "CAC rf_ac rfin 100p"
deck = f"""* fe pex + vco sch {tag}
{i}
{L}
{SUP}
VCM vcm vss {VCMS[c]}
VVBP vbp vss {vbp0}
RB0 b0 {"vddv" if band & 1 else "vss"} 1
RB1 b1 {"vddv" if band & 2 else "vss"} 1
IBV vddv ivco 50u
IB1 vdd ilna 50u
IB2 vdd igm 50u
IB3 vdd itiai 50u
IB4 vdd itiaq 50u
CLD ck vss 15f
""" + WIRES + f"""
VRF rf_src 0 sin(0 {2*amp} {frf})
RS rf_src rf_ac 50
{RFN}
XVCO vbp ivco b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck vddv vss vco_maneatis4
XLNA rfin ilna lnap lnan vdd vss lna_nc_r5
XGM lnap lnan igm gmp gmn vdd vss rf_gm
XPMIX gmp gmn p0 p1 p2 p3 p4 p5 p6 p7 mip min mqp mqn vdd vss pmix_iq
XTIAI mip min itiai vcm oip oin vdd vss tia_if
XTIAQ mqp mqn itiaq vcm oqp oqn vdd vss tia_if
.options rshunt=1e12
.control
set num_threads=2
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
linearize v(oip) v(oin) v(oqp) v(oqn) v(vss) v(vdd) v(rfin) v(p0) v(p1) v(p2) v(p3) v(p4) v(p5) v(p6) v(p7)
wrdata {out} v(oip)-v(oin) v(oqp)-v(oqn) v(p0) v(p1) v(p2) v(p3) v(p4) v(p5) v(p6) v(p7) v(vss) v(vdd) v(rfin)
.endc
.end
"""
o = ng(deck, f"s8_{tag}", 90000)
open(os.path.join(HERE, f"s8_{tag}.meas"), "w").write(o)
per = (g(o, "tv2") - g(o, "tv1"))/100; fv = 1/per; fif = frf - 2*fv
d = np.loadtxt(out); t = d[:, 0]
for win in (0.75e-6, 1.5e-6):
    m = t >= t[-1] - round(win*abs(fif))/abs(fif); e = np.exp(-2j*np.pi*fif*t[m])
    vi = d[m, 1] - d[m, 1].mean(); vq = d[m, 3] - d[m, 3].mean(); z = vi + 1j*vq; cp = abs(np.mean(z*e)); cn = abs(np.mean(z*np.conj(e))); ci = np.mean(vi*e); cq = np.mean(vq*e)
    print(f"{c} wires {case}, VBP {vbp0:.4f}, window {win*1e6:.2f} us: f_VCO {fv/1e6:.3f} MHz, f_IF {fif/1e6:+.3f} MHz, gain {20*np.log10(cp/amp):+.2f} dB, I {2*abs(ci)*1e3:.3f} / Q {2*abs(cq)*1e3:.3f} mV, "
          f"Q/I {20*np.log10(abs(cq)/abs(ci)):+.2f} dB, phase {np.degrees(np.angle(cq/ci)):+.2f} deg, IRR {20*np.log10(cp/cn):.1f} dB, offset I {d[m,1].mean()*1e3:+.2f} / Q {d[m,3].mean()*1e3:+.2f} mV", flush=True)
print(f"   duty {(g(o,'tf1')-g(o,'tv1'))/per*100:.1f} %, phase error of P1..P3 against P0 (deg): " + " ".join("%+.2f" % ((g(o, "tq%d" % k) - g(o, "tv1"))/per*360 - 45*k) for k in (1, 2, 3)), flush=True)
