#!/usr/bin/env python3
"""Test Miller + C_VBP shunt ratio & diode-clamped CMFB on rf_gm for PM > 70 deg on BOTH loop breaks!"""
import os, re, subprocess
from concurrent.futures import ThreadPoolExecutor

PDK = os.path.expanduser("~/pdk/gf180mcuD/libs.tech/ngspice")
NET = "/home/noritsuna/GPS/rev5_hybrid_gmfix/sim/netlist/gnss_afe_analog_r5.spice"
OUT = "/home/noritsuna/GPS/rev5_hybrid_r5b/sim/tune2"

with open(NET) as f:
    RAW_NET = f.read()
SUB_ORIG = re.search(r"^\.subckt\s+rf_gm\b.*?^\.ends\b[^\n]*", RAW_NET, re.M | re.S | re.I).group(0)

def inc_models(mos="typical", pas="typical"):
    return "\n".join([
        f".include {PDK}/design.ngspice",
        f".lib {PDK}/sm141064.ngspice {mos}",
        f".lib {PDK}/sm141064.ngspice bjt_{pas}",
        f".lib {PDK}/sm141064.ngspice diode_{pas}",
        f".lib {PDK}/sm141064.ngspice res_{pas}",
        f".lib {PDK}/sm141064.ngspice mimcap_{pas}",
    ])

def run_ng(tag, deck):
    p = os.path.join(OUT, f"{tag}.spice")
    with open(p, "w") as f:
        f.write(deck)
    r = subprocess.run(["ngspice", "-b", p], capture_output=True, text=True, timeout=60)
    res = {}
    for line in (r.stdout + "\n" + r.stderr).splitlines():
        mm = re.match(r"^\s*([a-zA-Z0-9_]+)\s*=\s*([-+0-9.eE]+)", line)
        if mm:
            res[mm.group(1).lower()] = float(mm.group(2))
    return tag, res

# Variants: (name, rm_l, cm_w, rbp_l, cvbp_w, mcmt_w, mcmt_nf, add_rshunt_vbp)
VARIANTS = [
    ("orig",                   "10u", "35e-6", "20u", None,    "16u", "2", None),
    # A: Larger RM (no! test smaller CM + C_VBP)
    ("cm15_rm5_cvbp35_25u",    "5u",  "15e-6", "20u", "35e-6", "8u",  "1", None),
    ("cm15_rm2_cvbp35_25u",    "2u",  "15e-6", "20u", "35e-6", "8u",  "1", None),
    ("cm10_rm2_cvbp35_25u",    "2u",  "10e-6", "20u", "35e-6", "8u",  "1", None),
    ("cm10_rm5_cvbp40_25u",    "5u",  "10e-6", "20u", "40e-6", "8u",  "1", None),
    ("cm10_rm2_cvbp40_12u",    "2u",  "10e-6", "20u", "40e-6", "4u",  "1", None),
    # B: Pure dominant pole at vbp_gm (no Miller CM_P/N at all, just big C_VBP + low-gm OTA!)
    ("nomil_cvbp45_12u_r10",   None,  None,    "10u", "45e-6", "4u",  "1", None),
    ("nomil_cvbp45_25u_r10",   None,  None,    "10u", "45e-6", "8u",  "1", None),
    ("nomil_cvbp50_12u_r20",   None,  None,    "20u", "50e-6", "4u",  "1", None),
    # C: Same-area reuse! Two 35u MIMs (CM_P + CM_N) BOTH tied vbp_gm -> VDD (4.9 pF!) + small OTA (12.5 uA) + RBP=10k
    ("nomil_2x35_12u_r20",     None,  None,    "20u", "2x35",  "4u",  "1", None),
    ("nomil_2x35_12u_r10",     None,  None,    "10u", "2x35",  "4u",  "1", None),
    ("nomil_2x35_25u_r10",     None,  None,    "10u", "2x35",  "8u",  "1", None),
    # D: Keep RM_P/N as 15k..20k + 2x35u C_VBP? No, test RM=2u + 15u CM + 35u C_VBP + RBP=10k
    ("cm15_rm2_cvbp35_12u_r10","2u",  "15e-6", "10u", "35e-6", "4u",  "1", None),
    ("cm10_rm2_cvbp35_12u_r10","2u",  "10e-6", "10u", "35e-6", "4u",  "1", None),
    # E: Same existing devices! Just keep CM_P/N = 35u as vbp_gm->VDD (zero layout growth!), remove/bypass RM_P/N, MCMT=4u (12.5uA)
    ("reuse_2x35_4u_r10_l2",   None,  None,    "10u", "2x35",  "4u",  "1", "ota_L2"),
]

jobs = []
for vname, rm_l, cm_w, rbp_l, cvbp_w, mcmt_w, mcmt_nf, extra in VARIANTS:
    lines = []
    for ln in SUB_ORIG.splitlines():
        low = ln.lower()
        if low.startswith("xrm_p ") or low.startswith("xrm_n "):
            if rm_l is None:
                continue
            ln = re.sub(r"r_length=\S+", f"r_length={rm_l}", ln)
        elif low.startswith("xcm_p ") or low.startswith("xcm_n "):
            if cm_w is None:
                continue
            ln = re.sub(r"c_width=\S+", f"c_width={cm_w}", ln)
            ln = re.sub(r"c_length=\S+", f"c_length={cm_w}", ln)
        elif low.startswith("xrbp_p ") or low.startswith("xrbp_n "):
            ln = re.sub(r"r_length=\S+", f"r_length={rbp_l}", ln)
        elif low.startswith("xmcmt "):
            ln = re.sub(r"\bW=\S+", f"W={mcmt_w}", ln)
            ln = re.sub(r"\bnf=\S+", f"nf={mcmt_nf}", ln)
        elif extra == "ota_L2" and (low.startswith("xmcm1 ") or low.startswith("xmcm2 ")):
            ln = re.sub(r"\bL=\S+", "L=2u", ln)
            ln = re.sub(r"\bW=\S+", "W=4u", ln)
            ln = re.sub(r"\bnf=\S+", "nf=1", ln)
        lines.append(ln)
    if cvbp_w == "2x35":
        lines.insert(-1, "XCVBP1 vbp_gm VDD cap_mim_2f0_m4m5_noshield c_width=35e-6 c_length=35e-6")
        lines.insert(-1, "XCVBP2 vbp_gm VDD cap_mim_2f0_m4m5_noshield c_width=35e-6 c_length=35e-6")
    elif cvbp_w is not None:
        lines.insert(-1, f"XCVBP vbp_gm VDD cap_mim_2f0_m4m5_noshield c_width={cvbp_w} c_length={cvbp_w}")
    sub_m = "\n".join(lines)

    # Break at vbp_gm -> RBP_P/N (TRUE total loop!)
    sub_stb = []
    for ln in sub_m.splitlines():
        if ln.lower().startswith("xrbp_p ") or ln.lower().startswith("xrbp_n "):
            ln = ln.replace(" vbp_gm ", " vbp_drv ")
        sub_stb.append(ln)
    sub_stb.insert(-1, "LBRK vbp_gm vbp_drv 1g")
    sub_stb.insert(-1, "CBRK vbp_drv vbp_inj 1g")
    sub_stb.insert(-1, "VINJ vbp_inj 0 dc 0 ac 1")
    sub_stb_txt = "\n".join(sub_stb)

    for cname, mos, pas, temp, vdd in [
        ("tt27", "typical", "typical", 27, 3.3),
        ("ttm40", "typical", "typical", -40, 3.3),
        ("ss85", "ss", "ss", 85, 3.135),
        ("ffm40", "ff", "ff", -40, 3.63),
    ]:
        deck = f"""* RF_GM {vname} {cname}
{inc_models(mos, pas)}
{sub_stb_txt}
VDD vdd 0 {vdd}
IREF vdd iref 50u
VINP inp 0 1.65
VINN inn 0 1.65
X1 inp inn iref outp outn vdd 0 rf_gm
RL outp outn 200
.temp {temp}
.control
set num_threads=1
ac dec 40 100 10g
let lg = -v(x1.vbp_gm)
let lgdb = db(lg)
let lgph = 180/pi*cph(lg)
meas ac dcg find lgdb at=100
meas ac ugf when lgdb=0 fall=1
meas ac ph_ugf find lgph when lgdb=0 fall=1
let pm = 180 + ph_ugf
meas ac f180 when lgph=-180 fall=1
meas ac g180 find lgdb at=f180
print dcg ugf pm g180
quit
.endc
.end
"""
        jobs.append((f"rfa_{vname}_{cname}", deck))

    # RF gain @ 1.57542 GHz
    deck_rf = f"""* RF_GM RF {vname}
{inc_models("typical", "typical")}
{sub_m}
VDD vdd 0 3.3
IREF vdd iref 50u
VS vin 0 dc 0 ac 1
RS1 vin inp 50
RS2 0 inn 50
X1 inp inn iref outp outn vdd 0 rf_gm
RLP outp vcm 100
RLN outn vcm 100
VVCM vcm 0 0.80
.temp 27
.control
set num_threads=1
ac dec 20 100meg 3g
let gdb = db(v(outp) - v(outn))
meas ac g1575 find gdb at=1.57542g
print g1575
quit
.endc
.end
"""
    jobs.append((f"rfa_{vname}_rf", deck_rf))

res = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    for tag, vals in ex.map(lambda x: run_ng(*x), jobs):
        res[tag] = vals

print(f"{'Variant':24s} | {'G@1.575':>7s} | {'DCG':>5s} | {'TT27':>6s} | {'TT-40':>6s} | {'SS85':>6s} | {'FF-40':>6s} | {'GM(FF-40)':>9s}")
print("-" * 92)
for vname, *_ in VARIANTS:
    rf = res[f"rfa_{vname}_rf"]
    pms = [res[f"rfa_{vname}_{c}"].get("pm", -99) for c in ["tt27", "ttm40", "ss85", "ffm40"]]
    dcg = res[f"rfa_{vname}_tt27"].get("dcg", 0)
    gm = -res[f"rfa_{vname}_ffm40"].get("g180", 0)
    print(f"{vname:24s} | {rf.get('g1575',-99):6.2f}d | {dcg:4.1f}d | {pms[0]:5.1f}° | {pms[1]:5.1f}° | {pms[2]:5.1f}° | {pms[3]:5.1f}° | {gm:8.1f}dB")
