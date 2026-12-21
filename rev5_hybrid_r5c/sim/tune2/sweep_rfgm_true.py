#!/usr/bin/env python3
"""Test BOTH true total loop stability (broken at vbp_gm -> RBP) AND closed-loop step response on rf_gm."""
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

# Variants: (name, rm_l, rbp_l, cm_w, mcmt_w, mcmt_nf)
VARIANTS = [
    ("orig_rm10_rbp20_c35",  "10u", "20u", "35e-6", "16u", "2"),
    ("rm5_rbp10_c35_50u",    "5u",  "10u", "35e-6", "16u", "2"),
    ("rm5_rbp5_c35_50u",     "5u",  "5u",  "35e-6", "16u", "2"),
    ("rm4_rbp5_c35_50u",     "4u",  "5u",  "35e-6", "16u", "2"),
    ("rm3_rbp5_c35_50u",     "3u",  "5u",  "35e-6", "16u", "2"),
    ("rm5_rbp5_c35_25u",     "5u",  "5u",  "35e-6", "8u",  "1"),
    ("rm4_rbp5_c35_25u",     "4u",  "5u",  "35e-6", "8u",  "1"),
    ("rm5_rbp5_c25_25u",     "5u",  "5u",  "25e-6", "8u",  "1"),
    ("rm6_rbp5_c35_25u",     "6u",  "5u",  "35e-6", "8u",  "1"),
    ("rm5_rbp4_c35_25u",     "5u",  "4u",  "35e-6", "8u",  "1"),
]

jobs = []
for vname, rm_l, rbp_l, cm_w, mcmt_w, mcmt_nf in VARIANTS:
    lines = []
    for ln in SUB_ORIG.splitlines():
        low = ln.lower()
        if low.startswith("xrm_p ") or low.startswith("xrm_n "):
            ln = re.sub(r"r_length=\S+", f"r_length={rm_l}", ln)
        elif low.startswith("xrbp_p ") or low.startswith("xrbp_n "):
            ln = re.sub(r"r_length=\S+", f"r_length={rbp_l}", ln)
        elif low.startswith("xcm_p ") or low.startswith("xcm_n "):
            ln = re.sub(r"c_width=\S+", f"c_width={cm_w}", ln)
            ln = re.sub(r"c_length=\S+", f"c_length={cm_w}", ln)
        elif low.startswith("xmcmt "):
            ln = re.sub(r"\bW=\S+", f"W={mcmt_w}", ln)
            ln = re.sub(r"\bnf=\S+", f"nf={mcmt_nf}", ln)
        lines.append(ln)
    sub_m = "\n".join(lines)

    # Break at vbp_gm -> RBP_P/N (breaks BOTH outer CMFB + inner Miller loop!)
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
        deck = f"""* RF_GM TRUE STB {vname} {cname}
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
ac dec 40 1k 10g
let lg = -v(x1.vbp_gm)
let lgdb = db(lg)
let lgph = 180/pi*cph(lg)
meas ac ugf when lgdb=0 fall=1
meas ac ph_ugf find lgph when lgdb=0 fall=1
let pm = 180 + ph_ugf
print ugf pm
quit
.endc
.end
"""
        jobs.append((f"rft_{vname}_{cname}", deck))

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
    jobs.append((f"rft_{vname}_rf", deck_rf))

res = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    for tag, vals in ex.map(lambda x: run_ng(*x), jobs):
        res[tag] = vals

print(f"{'Variant':22s} | {'G@1.575G':>8s} | {'TT27 PM':>8s} | {'TT-40 PM':>8s} | {'SS85 PM':>8s} | {'FF-40 PM':>8s}")
print("-" * 78)
for vname, *_ in VARIANTS:
    rf = res[f"rft_{vname}_rf"]
    pms = [res[f"rft_{vname}_{c}"].get("pm", -99) for c in ["tt27", "ttm40", "ss85", "ffm40"]]
    print(f"{vname:22s} | {rf.get('g1575',-99):7.2f}d | {pms[0]:7.1f}° | {pms[1]:7.1f}° | {pms[2]:7.1f}° | {pms[3]:7.1f}°")
