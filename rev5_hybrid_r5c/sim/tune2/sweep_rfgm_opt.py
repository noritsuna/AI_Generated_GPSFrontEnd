#!/usr/bin/env python3
"""Optimize RF_GM CMFB with ZERO area growth and ZERO RF gain loss (target PM > 75 deg all corners!)."""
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

# Variants: (name, rm_l, cm_w, rbp_l, mcmt_w, mcmt_nf, mcm_w, mcm_l, mcm_nf, mpcm_w, mpcm_nf, diode_mode)
VARIANTS = [
    ("orig",                   "10u", "35e-6", "20u", "16u", "2", "8u", "1u", "2", "16u", "4", False),
    # Reduce OTA gm (smaller tail + longer L) with existing CM_P/N = 35u
    ("rm5_rbp10_t4u_m4u2u",    "5u",  "35e-6", "10u", "4u",  "1", "4u", "2u", "1", "8u",  "2", False),
    ("rm5_rbp10_t4u_m2u4u",    "5u",  "35e-6", "10u", "4u",  "1", "2u", "4u", "1", "8u",  "2", False),
    ("rm10_rbp10_t4u_m2u4u",   "10u", "35e-6", "10u", "4u",  "1", "2u", "4u", "1", "8u",  "2", False),
    ("rm10_rbp20_t4u_m2u4u",   "10u", "35e-6", "20u", "4u",  "1", "2u", "4u", "1", "8u",  "2", False),
    ("rm5_rbp20_t4u_m2u4u",    "5u",  "35e-6", "20u", "4u",  "1", "2u", "4u", "1", "8u",  "2", False),
    ("rm10_rbp10_t2u_m2u4u",   "10u", "35e-6", "10u", "2u",  "1", "2u", "4u", "1", "8u",  "2", False),
    ("rm5_rbp10_t2u_m2u4u",    "5u",  "35e-6", "10u", "2u",  "1", "2u", "4u", "1", "8u",  "2", False),
    # Also try diode-clamped CMFB (MPCM2 diode-connected? No, swap MCM1/MCM2 polarity + diode MP at vbp_gm -> just like tia_if!)
    ("diode_cm2x35_r10_t16u",  None,  "35e-6", "10u", "16u", "2", "8u", "1u", "2", "16u", "4", True),
    ("diode_cm2x35_r20_t16u",  None,  "35e-6", "20u", "16u", "2", "8u", "1u", "2", "16u", "4", True),
    ("diode_cm2x35_r20_t8u",   None,  "35e-6", "20u", "8u",  "1", "4u", "1u", "1", "8u",  "2", True),
]

jobs = []
for vname, rm_l, cm_w, rbp_l, mcmt_w, mcmt_nf, mcm_w, mcm_l, mcm_nf, mpcm_w, mpcm_nf, dmode in VARIANTS:
    lines = []
    for ln in SUB_ORIG.splitlines():
        low = ln.lower()
        if dmode:
            if low.startswith("xrm_p ") or low.startswith("xrm_n "):
                continue
            elif low.startswith("xcm_p "):
                ln = f"XCM_P vbp_gm VDD cap_mim_2f0_m4m5_noshield c_width={cm_w} c_length={cm_w}"
            elif low.startswith("xcm_n "):
                ln = f"XCM_N vbp_gm VDD cap_mim_2f0_m4m5_noshield c_width={cm_w} c_length={cm_w}"
            elif low.startswith("xrbp_p ") or low.startswith("xrbp_n "):
                ln = re.sub(r"r_length=\S+", f"r_length={rbp_l}", ln)
            elif low.startswith("xmcmt "):
                ln = re.sub(r"\bW=\S+", f"W={mcmt_w}", ln)
                ln = re.sub(r"\bnf=\S+", f"nf={mcmt_nf}", ln)
            elif low.startswith("xmcm1 "):
                # Diode-clamped: vcm_o rises -> I(MCM2) drops -> I(MPCM2 diode) drops -> vbp_gm RISES!
                # So MCM1(G=vcm_o, D=VDD), MCM2(G=vcm_ref, D=vbp_gm), MPCM2 diode(D=vbp_gm, G=vbp_gm, S=VDD)!
                ln = ln.replace(" cmoa ", " VDD ")
                ln = re.sub(r"\bW=\S+", f"W={mcm_w}", ln)
                ln = re.sub(r"\bL=\S+", f"L={mcm_l}", ln)
                ln = re.sub(r"\bnf=\S+", f"nf={mcm_nf}", ln)
            elif low.startswith("xmcm2 "):
                ln = re.sub(r"\bW=\S+", f"W={mcm_w}", ln)
                ln = re.sub(r"\bL=\S+", f"L={mcm_l}", ln)
                ln = re.sub(r"\bnf=\S+", f"nf={mcm_nf}", ln)
            elif low.startswith("xmpcm1 "):
                continue
            elif low.startswith("xmpcm2 "):
                ln = ln.replace(" cmoa ", " vbp_gm ")
                ln = re.sub(r"\bW=\S+", f"W={mpcm_w}", ln)
                ln = re.sub(r"\bnf=\S+", f"nf={mpcm_nf}", ln)
                # wait: MP_P is 128u/0.35u (2 mA). At 12.5uA or 25uA, diode PMOS at vbp_gm needs to match Vgs(MP_P)!
                # 128u/0.35u @ 2mA -> 1/80 = 1.6u/0.35u @ 25uA! Let's use W=3.2u L=0.7u? Or W=1.6u L=0.35u!
                ln = re.sub(r"\bW=\S+", "W=2u", ln)
                ln = re.sub(r"\bL=\S+", "L=0.35u", ln)
                ln = re.sub(r"\bnf=\S+", "nf=1", ln)
        else:
            if low.startswith("xrm_p ") or low.startswith("xrm_n "):
                ln = re.sub(r"r_length=\S+", f"r_length={rm_l}", ln)
            elif low.startswith("xcm_p ") or low.startswith("xcm_n "):
                ln = re.sub(r"c_width=\S+", f"c_width={cm_w}", ln)
                ln = re.sub(r"c_length=\S+", f"c_length={cm_w}", ln)
            elif low.startswith("xrbp_p ") or low.startswith("xrbp_n "):
                ln = re.sub(r"r_length=\S+", f"r_length={rbp_l}", ln)
            elif low.startswith("xmcmt "):
                ln = re.sub(r"\bW=\S+", f"W={mcmt_w}", ln)
                ln = re.sub(r"\bnf=\S+", f"nf={mcmt_nf}", ln)
            elif low.startswith("xmcm1 ") or low.startswith("xmcm2 "):
                ln = re.sub(r"\bW=\S+", f"W={mcm_w}", ln)
                ln = re.sub(r"\bL=\S+", f"L={mcm_l}", ln)
                ln = re.sub(r"\bnf=\S+", f"nf={mcm_nf}", ln)
            elif low.startswith("xmpcm1 ") or low.startswith("xmpcm2 "):
                ln = re.sub(r"\bW=\S+", f"W={mpcm_w}", ln)
                ln = re.sub(r"\bnf=\S+", f"nf={mpcm_nf}", ln)
        lines.append(ln)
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
op
let vcm_o = v(x1.vcm_o)
let vcm_ref = v(x1.vcm_ref)
let cm_err = (vcm_o - vcm_ref)*1e3
print cm_err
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
        jobs.append((f"rfb_{vname}_{cname}", deck))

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
    jobs.append((f"rfb_{vname}_rf", deck_rf))

res = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    for tag, vals in ex.map(lambda x: run_ng(*x), jobs):
        res[tag] = vals

print(f"{'Variant':24s} | {'G@1.575':>7s} | {'DCG':>5s} | {'err':>6s} | {'TT27':>6s} | {'TT-40':>6s} | {'SS85':>6s} | {'FF-40':>6s} | {'GM(FF40)':>8s}")
print("-" * 98)
for vname, *_ in VARIANTS:
    rf = res[f"rfb_{vname}_rf"]
    pms = [res[f"rfb_{vname}_{c}"].get("pm", -99) for c in ["tt27", "ttm40", "ss85", "ffm40"]]
    dcg = res[f"rfb_{vname}_tt27"].get("dcg", 0)
    err = res[f"rfb_{vname}_tt27"].get("cm_err", 0)
    gm = -res[f"rfb_{vname}_ffm40"].get("g180", 0)
    print(f"{vname:24s} | {rf.get('g1575',-99):6.2f}d | {dcg:4.1f}d | {err:+5.1f}m | {pms[0]:5.1f}° | {pms[1]:5.1f}° | {pms[2]:5.1f}° | {pms[3]:5.1f}° | {gm:7.1f}dB")
