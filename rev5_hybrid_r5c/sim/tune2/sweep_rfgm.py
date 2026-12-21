#!/usr/bin/env python3
"""Sweep RF_GM CMFB compensation (RM, RBP, MCMT) for PM > 70 deg across all corners + zero RF degradation."""
import os, re, subprocess
from concurrent.futures import ThreadPoolExecutor

PDK = os.path.expanduser("~/pdk/gf180mcuD/libs.tech/ngspice")
NET = "/home/noritsuna/GPS/rev5_hybrid_gmfix/sim/netlist/gnss_afe_analog_r5.spice"
OUT = "/home/noritsuna/GPS/rev5_hybrid_r5b/sim/tune2"

with open(NET) as f:
    RAW_NET = f.read()

m = re.search(r"^\.subckt\s+rf_gm\b.*?^\.ends\b[^\n]*", RAW_NET, re.M | re.S | re.I)
SUB_ORIG = m.group(0)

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

# Variants: (name, rm_w, rm_l, rbp_l, mcmt_w, mcmt_nf)
VARIANTS = [
    ("orig_rm10_rbp20_50u",  "1u", "10u", "20u", "16u", "2"),
    ("rm2_rbp20_50u",        "1u", "2u",  "20u", "16u", "2"),
    ("rm1_rbp20_50u",        "1u", "1u",  "20u", "16u", "2"),
    ("rm5_rbp10_50u",        "1u", "5u",  "10u", "16u", "2"),
    ("rm2_rbp10_50u",        "1u", "2u",  "10u", "16u", "2"),
    ("rm2_rbp5_50u",         "1u", "2u",  "5u",  "16u", "2"),
    ("rm2_rbp10_25u",        "1u", "2u",  "10u", "8u",  "1"),
    ("rm3_rbp10_25u",        "1u", "3u",  "10u", "8u",  "1"),
    ("rm5_rbp10_25u",        "1u", "5u",  "10u", "8u",  "1"),
    ("rm2_rbp20_25u",        "1u", "2u",  "20u", "8u",  "1"),
    ("rm5_rbp20_25u",        "1u", "5u",  "20u", "8u",  "1"),
]

jobs = []
for vname, rm_w, rm_l, rbp_l, mcmt_w, mcmt_nf in VARIANTS:
    lines = []
    for ln in SUB_ORIG.splitlines():
        low = ln.lower()
        if low.startswith("xrm_p ") or low.startswith("xrm_n "):
            ln = re.sub(r"r_width=\S+", f"r_width={rm_w}", ln)
            ln = re.sub(r"r_length=\S+", f"r_length={rm_l}", ln)
        elif low.startswith("xrbp_p ") or low.startswith("xrbp_n "):
            ln = re.sub(r"r_length=\S+", f"r_length={rbp_l}", ln)
        elif low.startswith("xmcmt "):
            ln = re.sub(r"\bW=\S+", f"W={mcmt_w}", ln)
            ln = re.sub(r"\bnf=\S+", f"nf={mcmt_nf}", ln)
        lines.append(ln)
    sub_m = "\n".join(lines)

    # Break at vcm_o -> MCM1 gate (true high-Z gate break = zero loading error!)
    sub_stb = []
    for ln in sub_m.splitlines():
        if ln.lower().startswith("xmcm1 "):
            ln = ln.replace(" vcm_o ", " vcm_g ")
        sub_stb.append(ln)
    sub_stb.insert(-1, "LBRK vcm_o vcm_g 1g")
    sub_stb.insert(-1, "CBRK vcm_g vcm_inj 1g")
    sub_stb.insert(-1, "VINJ vcm_inj 0 dc 0 ac 1")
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
ac dec 40 1k 10g
let lg = -v(x1.vcm_o)
let lgdb = db(lg)
let lgph = 180/pi*cph(lg)
meas ac dcg find lgdb at=1k
meas ac ugf when lgdb=0 fall=1
meas ac ph_ugf find lgph when lgdb=0 fall=1
let pm = 180 + ph_ugf
let gm_db = -99
meas ac f180 when lgph=-180 fall=1
meas ac g180 find lgdb at=f180
print dcg ugf pm g180
quit
.endc
.end
"""
        jobs.append((f"rfv_{vname}_{cname}", deck))

    # RF gain + noise @ 1.57542 GHz (with 100 ohm source like LNA out)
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
noise v(outp,outn) vs dec 10 500meg 2g
setplot noise1
meas sp vn1575 find inoise_spectrum at=1.57542g
print g1575 vn1575
quit
.endc
.end
"""
    jobs.append((f"rfv_{vname}_rf", deck_rf))

res = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    for tag, vals in ex.map(lambda x: run_ng(*x), jobs):
        res[tag] = vals

print(f"{'Variant':22s} | {'G@1.575G':>8s} | {'TT27 PM':>8s} | {'TT-40 PM':>8s} | {'SS85 PM':>8s} | {'FF-40 PM':>8s} | {'GM(TT-40)':>9s}")
print("-" * 88)
for vname, *_ in VARIANTS:
    rf = res[f"rfv_{vname}_rf"]
    pms = [res[f"rfv_{vname}_{c}"].get("pm", -99) for c in ["tt27", "ttm40", "ss85", "ffm40"]]
    gm40 = -res[f"rfv_{vname}_ttm40"].get("g180", 0)
    print(f"{vname:22s} | {rf.get('g1575',-99):7.2f}d | {pms[0]:7.1f}° | {pms[1]:7.1f}° | {pms[2]:7.1f}° | {pms[3]:7.1f}° | {gm40:8.1f}dB")
