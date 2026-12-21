"""Whole analog macro in one transient (2026-11-30): the top-level netlist of gnss_afe_analog_r5 with the PEX netlists of
LNA, RF gm, mixer, TIA, VCO, PLL core, reference buffer, IF block, bias generator and test block; the other cells are schematic.
Cold start (supplies applied at t = 0, VBP = VDD, VTN preset to the value the tuning master settles to), reference
16.368 MHz at REFIN, RF tone at 2 x 785.664 MHz + 4.092 MHz.  Checks: bias, PLL lock, IF tone at the ADC input, ADC bits.
Not included: top-level wiring parasitics, pads / bond wires, noise.   usage: s9.py corner band [gain: min|max] [amp_uV]"""
import sys, re
from pc import *
c = sys.argv[1]; band = int(sys.argv[2]); gn = sys.argv[3] if len(sys.argv) > 3 else "min"; amp = float(sys.argv[4])*1e-6 if len(sys.argv) > 4 else 50e-6
i, vdd = inc(c); i = i.replace(".option klu", ""); F0 = 785.664e6; frf = 2*F0 + 4.092e6; T = float(os.environ.get("TEND", "10e-6"))
PAR = os.environ.get("PAR")       # 1: add the top-level wiring capacitances (layout/mag/top_wires.json: to ground and net to net),
                                  #    bond wires (1.5 nH + 0.1 ohm per pad; VSS: 3 pads in parallel) and the pad capacitances
SEED = os.environ.get("SEED")   # device mismatch (PDK sw_stat_mismatch) with this seed
VTN0 = {"tt": 1.048, "ss": 1.184, "ff": 0.874}[c[:2]]; LBS = float(os.environ.get("LBS", "0.5"))   # VSS bond inductance in nH (0.5 = 3 wires in parallel)
DROP = os.environ.get("DROP")
MOD = set(filter(None, os.environ.get("MOD", "").split(",")))   # return-path question (2026-12-04): noadc = both ADCs removed; idealck = ADC clock from an ideal source instead of the PLL output fs; idealai = ADC bias currents from ideal sources instead of the shared mirror
tag = f"s9_{c}_{gn}" + ("_par" if PAR else "") + (f"_lbs{LBS:g}" if LBS != 0.5 else "") + (f"_mm{SEED}" if SEED else "") + (f"_d{DROP}" if DROP else "") + "".join("_" + m for m in sorted(MOD)) + os.environ.get("TAG", ""); out = os.path.join(HERE, tag + ".txt")
RAMP = os.environ.get("RAMP")      # supply ramp time (e.g. 50n) instead of a step at t = 0 (FF: the step does not converge at the first time point)
SUP = f"pwl(0 0 {RAMP} {vdd})" if RAMP else str(vdd)
IC = f".ic v(vtn)={VTN0}" if RAMP else f".ic v(vbp)={vdd} v(REFIN)={vdd/2:.3f} v(vtn)={VTN0}"
PEX = ['lna_nc_r5', 'rf_gm', 'pmix_iq', 'tia_if', 'vco_maneatis4', 'pll_core_r5', 'refbuf_r5', 'if_complex_r5', 'bgr_bias', 'test_r5']
# 2026-12-06 gmfix: rf_gm as schematic with the common-mode loop compensated differently (XCC_CM removed; 10 kohm + MIM of GMFIXC um square
# from each internal output to vbp_gm).  gmsch: rf_gm as schematic, unchanged (reference for gmfix).
def gmfix(t):
    if "gmfix" not in MOD: return t
    m = re.search(r"^\.subckt rf_gm (.*?)$.*?^\.ends.*?$", t, flags=re.M | re.S | re.I); sub = m.group(0); new = [l for l in sub.split("\n") if l.split()[0].upper() != "XCC_CM"]; assert len(new) == sub.count("\n")
    cw = os.environ.get("GMFIXC", "35")
    for x, o_ in (("P", "on_i"), ("N", "op_i")): new.insert(-1, f"XRM_{x} {o_} mil_{x} VSS ppolyf_u_1k r_width=1u r_length=10u\nXCM_{x} mil_{x} vbp_gm cap_mim_2f0_m4m5_noshield c_width={cw}e-6 c_length={cw}e-6 m=1")
    return t.replace(sub, "\n".join(new))
if MOD & {"gmfix", "gmsch"}: PEX.remove("rf_gm")
PEX += [x for x in os.environ.get("PEXADD", "").split(",") if x]   # 2026-12-12: further cells as extracted netlists (e.g. gm_master_r5)
src = open(R5 + "/sim/netlist/gnss_afe_analog_r5.spice").read().replace("\n+", " ").splitlines()
top = []; ins = False
for l in src:
    ll = l.lower()
    if ll.startswith(".subckt"): ins = True
    elif ll.startswith(".ends"): ins = False
    elif not ins and l.strip() and l[0] not in "*." : top.append(l)
MODX = ""
if "noadc" in MOD: top = [l for l in top if l.split()[0] not in ("XADI", "XADQ")]
# 2026-12-06 (where does the 3.7 MHz line of the open-loop run enter?):  nomix = mixer removed (the RF gm outputs get 200 ohm to an ideal 0.785 V);
# nolna = LNA and RF gm removed (the mixer still switches, nothing drives it);  noref = no reference clock (REFIN static)
if "nomix" in MOD: top = [l for l in top if l.split()[0] != "XPMIX"]
if "nolna" in MOD: top = [l for l in top if l.split()[0] not in ("XLNA", "XRFGM")]
if "idealck" in MOD:
    top = [l.replace(" fs ", " fs_id ") if l.split()[0] in ("XADI", "XADQ") else l for l in top]; MODX += f"VFSID fs_id 0 pulse(0 {vdd} 1.2u 1n 1n {0.5/16.368e6-1e-9} {1/16.368e6})\n"
if "holdvbp" in MOD:   # 2026-12-05: PLL loop opened - the PLL output is disconnected from the VCO control node, which is held by an ideal source (VH = settled value)
    VH = os.environ.get("VH", "1.4151"); n0 = len(top)
    top = [l.replace(" vbp fs ", " vbp_pll fs ") if l.split()[0] == "XPLL" else l for l in top]; assert any(" vbp_pll " in l for l in top)
    MODX += f"VVBPH vbp 0 pwl(0 {vdd} 1u {vdd} 2u {VH})\n"
if "nomix" in MOD: MODX += f"VGMT gm_t 0 pwl(0 0 1u 0.785)\nRGMTP gm_p gm_t 200\nRGMTN gm_n gm_t 200\n"
if "idealai" in MOD:
    IAUX = float(os.environ.get("IAUX", "42.7e-6")); top = [l for l in top if l.split()[0] not in ("XMPAUX_AI", "XMPAUX_AQ")]
    MODX += f"IAI VDD i_ai pwl(0 0 1u {IAUX})\nIAQ VDD i_aq pwl(0 0 1u {IAUX})\n"
gbits = {"max": "111111", "min": "000000"}.get(gn, gn)   # gain: min, max, or six bits G1A G1B G2A G2B G3A G3B (2026-12-05)
dig = {**{k: (vdd if b == "1" else 0) for k, b in zip(("IG1A", "IG1B", "IG2A", "IG2B", "IG3A", "IG3B"), gbits)}, **{f"AFC{k}": (vdd if k == 7 else 0) for k in range(8)},
       "ICP2": 0, "BWK": vdd, "BWN": 0, "TA0": 0, "TA1": 0, "TA2": 0, "AM0": 0, "AM1": 0, "AM2": 0, "AM3": 0,
       "B0": vdd if band & 1 else 0, "B1": vdd if band & 2 else 0}
if PAR:
    import json
    W = json.load(open(R5 + "/layout/mag/top_wires.json")); names = {l.split()[k].lower() for l in top for k in range(1, len(l.split())) if "=" not in l.split()[k]} | {k.lower() for k in dig}
    ext = []; n = 0
    # DROP (in-band leftover question, 2026-12-03): leave out selected net-to-net couplings.  vcm: vcm_bg to the TIA / ADC-input nets;  bits: every coupling of the four ADC output bits
    SIGN = {"tia_ip", "tia_in", "tia_qp", "tia_qn", "aip", "ain", "aqp", "aqn"}; BITS = {"i_sign", "i_mag", "q_sign", "q_mag"}; ADCIN = {"aip", "ain", "aqp", "aqn"}   # adc: every coupling of the four ADC-input nets
    def dropped(a, b):
        a, b = a.lower(), b.lower()
        return (DROP == "vcm" and ((a == "vcm_bg" and b in SIGN) or (b == "vcm_bg" and a in SIGN))) or (DROP == "bits" and (a in BITS or b in BITS)) or (DROP == "adc" and (a in ADCIN or b in ADCIN))
    for a, q in W.items():
        if a.lower() not in names: continue
        n += 1; ext.append(f"CWG{n} {a} VSS {q['c']*1e15:.3f}f")
        for b, v in q["cc"].items():
            if a < b and b.lower() in names and v > 0.2e-15 and not dropped(a, b): n += 1; ext.append(f"CWC{n} {a} {b} {v*1e15:.3f}f")
    SUPPLY = f"""VVDD vdda_ext 0 {SUP}
LBA vdda_ext vdda_b 1.5n
RBA vdda_b VDD 0.1
VVDDV vddv_ext 0 {SUP}
LBV vddv_ext vddv_b 1.5n
RBV vddv_b VDDV 0.1
LBS VSS vss_b {LBS}n
RBS vss_b 0 {0.0667*LBS:.4f}
CPA VDD VSS 10p
CPV VDDV VSS 10p
""" + "\n".join(ext)
    RFNET = "CAC rf_ac rf_b 100p\nLBR rf_b RFIN 1.5n\nCPR RFIN VSS 0.33p\nCPREF REFIN VSS 0.33p"
else:
    SUPPLY = f"VVDD VDD 0 {SUP}\nVVDDV VDDV 0 {SUP}\nVVSS VSS 0 0"; RFNET = "CAC rf_ac RFIN 100p"
sav = "vbp vtn vcm_bg vbg_mon vcm_gm fs fb refck tia_ip tia_in tia_qp tia_qn aip ain aqp aqn I_SIGN I_MAG Q_SIGN Q_MAG p0 p2 VCTRL VC_HI VC_LO IBIAS VBGT i(VVDD) i(VVDDV)".split() + (["VSS", "VDD", "VDDV"] if PAR else []) + os.environ.get("SAVX", "").split()   # SAVX: more nodes to record (appended, so the column order of the others is unchanged)
deck = f"""* whole macro {c} band {band} gain {gn}
{i}
{(".param sw_stat_mismatch=1" + chr(10) + ".option seed=" + SEED) if SEED else ""}
{(lambda p: gm_pexfix(p, cw=os.environ.get("GMFIXC", "35")) if "gmpfix" in MOD else p)(gmfix(plib(PEX, noisy=False)))}
{SUPPLY}
""" + "\n".join(f"VD_{k} {k} 0 {v}" for k, v in dig.items()) + f"""
VREF ref_src 0 sin(0 {0 if "noref" in MOD else 0.4} 16.368e6)
CREF ref_src REFIN 1n
VRF rf_src 0 sin(0 {2*amp} {frf})
RS rf_src rf_ac 50
{RFNET}
RIBIAS IBIAS 0 10k
{MODX}CL1 VCTRL 0 10p
CL2 AFCOUT 0 10p
CL3 ATI 0 2p
CL4 ATQ 0 2p
CL5 AMUX 0 2p
CL6 VBGT 0 2p
CL7 FBT 0 50f
CL8 REFT 0 50f
CL9 CLKOUT 0 50f
CL10 I_SIGN 0 30f
CL11 I_MAG 0 30f
CL12 Q_SIGN 0 30f
CL13 Q_MAG 0 30f
""" + "\n".join(top) + f"""
{IC}
.options reltol={os.environ.get("RELTOL", "3e-3")} rshunt=1e12
.save {' '.join(s if s.startswith('i(') else 'v(%s)' % s for s in sav)}
.control
set num_threads=4
tran 25p {T} uic
meas tran tv1 when v(p0)={vdd/2:.3f} rise=1 from={T-0.4e-6} to={T-1e-8}
meas tran tv2 when v(p0)={vdd/2:.3f} rise=201 from={T-0.4e-6} to={T-1e-8}
meas tran idd avg i(VVDD) from={T-1e-6} to={T}
meas tran iddv avg i(VVDDV) from={T-1e-6} to={T}
linearize
wrdata {out} {' '.join(s if s.startswith('i(') else 'v(%s)' % s for s in sav)}
.endc
.end
"""
o = ng(deck, tag, 200000)
import s9post; s9post.report(c, band, gn, amp, out, o, sav, vdd, frf)
