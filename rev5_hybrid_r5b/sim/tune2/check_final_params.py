#!/usr/bin/env python3
"""Verify final rev.5b tuning parameters against the latest gmfix netlist."""
import os, re, subprocess
from concurrent.futures import ThreadPoolExecutor

PDK = os.path.expanduser("~/pdk/gf180mcuD/libs.tech/ngspice")
NET = "/home/noritsuna/GPS/rev5_hybrid_gmfix/sim/netlist/gnss_afe_analog_r5.spice"
OUT = "/home/noritsuna/GPS/rev5_hybrid_r5b/sim/tune2"
os.makedirs(OUT, exist_ok=True)

with open(NET) as f:
    RAW_NET = f.read()

def extract_subckt(name):
    m = re.search(rf"^\.subckt\s+{re.escape(name)}\b.*?^\.ends\b[^\n]*", RAW_NET, re.M | re.S | re.I)
    if not m:
        raise ValueError(f"subckt {name} not found")
    return m.group(0)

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
    return tag, r.returncode, r.stdout + "\n" + r.stderr

def parse_vals(txt):
    res = {}
    for line in txt.splitlines():
        m = re.match(r"^\s*([a-zA-Z0-9_]+)\s*=\s*([-+0-9.eE]+)", line)
        if m:
            res[m.group(1).lower()] = float(m.group(2))
    return res

# 1. RF_GM: RM_P/N = 4u, 5u, 6u, 7u, 10u
def test_rf_gm():
    sub = extract_subckt("rf_gm")
    jobs = []
    for rm_l in ["4u", "5u", "6u", "7u", "10u"]:
        lines = []
        for ln in sub.splitlines():
            if ln.lower().startswith("xrm_p ") or ln.lower().startswith("xrm_n "):
                ln = re.sub(r"r_length=\S+", f"r_length={rm_l}", ln)
            lines.append(ln)
        sub_m = "\n".join(lines)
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
            deck = f"""* RF_GM STB {rm_l} {cname}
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
meas ac dcgain find lgdb at=1k
meas ac ugf when lgdb=0 fall=1
meas ac ph_ugf find lgph when lgdb=0 fall=1
let pm = 180 + ph_ugf
print dcgain ugf pm
quit
.endc
.end
"""
            jobs.append((f"rfgm2_stb_{rm_l}_{cname}", deck))
        deck_rf = f"""* RF_GM Gain {rm_l}
{inc_models("typical", "typical")}
{sub_m}
VDD vdd 0 3.3
IREF vdd iref 50u
VINP inp 0 dc 1.65 ac 0.5
VINN inn 0 dc 1.65 ac -0.5
X1 inp inn iref outp outn vdd 0 rf_gm
RLP outp vcm 100
RLN outn vcm 100
VVCM vcm 0 0.80
.temp 27
.control
set num_threads=1
ac dec 20 100meg 3g
let vdiff = v(outp) - v(outn)
let gdb = db(vdiff)
let idiff = (v(outp) - v(outn))/200
let gm_ms = mag(idiff)*1e3
meas ac gain_1575 find gdb at=1.57542g
meas ac gm_1575 find gm_ms at=1.57542g
print gain_1575 gm_1575
quit
.endc
.end
"""
        jobs.append((f"rfgm2_rf_{rm_l}", deck_rf))
    return jobs

# 2. TIA_IF L=1u matched PMOS mirror check (both old vs new)
def test_tia():
    sub_old = extract_subckt("tia_if")
    lines = []
    for ln in sub_old.splitlines():
        low = ln.lower()
        if low.startswith("xmp_loc "):
            ln = re.sub(r"\bW=\S+", "W=16u", ln)
            ln = re.sub(r"\bL=\S+", "L=1u", ln)
            ln = re.sub(r"\bnf=\S+", "nf=2", ln)
        elif low.startswith("xm2r_p "):
            ln = re.sub(r"\bW=\S+", "W=32u", ln)
            ln = re.sub(r"\bL=\S+", "L=1u", ln)
            ln = re.sub(r"\bnf=\S+", "nf=4", ln)
        elif low.startswith("xmc1t "):
            ln = re.sub(r"\bW=\S+", "W=16u", ln)
            ln = re.sub(r"\bL=\S+", "L=1u", ln)
            ln = re.sub(r"\bnf=\S+", "nf=2", ln)
        elif low.startswith("xmc2t "):
            ln = re.sub(r"\bW=\S+", "W=64u", ln)
            ln = re.sub(r"\bL=\S+", "L=1u", ln)
            ln = re.sub(r"\bnf=\S+", "nf=8", ln)
        elif low.startswith("xmt1 "):
            ln = re.sub(r"\bnf=\S+", "nf=16", ln)
        lines.append(ln)
    sub_new = "\n".join(lines)
    jobs = []
    for mode, sub_m in [("old", sub_old), ("new", sub_new)]:
        for cname, mos, pas, temp, vdd in [
            ("tt27", "typical", "typical", 27, 3.3),
            ("ss85", "ss", "ss", 85, 3.135),
            ("ffm40", "ff", "ff", -40, 3.63),
            ("fs27", "fs", "typical", 27, 3.3),
            ("sf27", "sf", "typical", 27, 3.3),
        ]:
            deck_dc = f"""* TIA DC {mode} {cname}
{inc_models(mos, pas)}
{sub_m}
VDD vdd 0 {vdd}
IREF vdd iref 50u
VVCM vcm 0 0.80
IINP vcm inp dc 0 ac 0.5u
IINN vcm inn dc 0 ac -0.5u
X1 inp inn iref vcm outp outn vdd 0 tia_if
.temp {temp}
.control
set num_threads=1
op
let id_loc = abs(@m.x1.xmp_loc.m0[id])
let id_t1 = abs(@m.x1.xmt1.m0[id])
let id_2r = abs(@m.x1.xm2r_p.m0[id])
let id_c1 = abs(@m.x1.xmc1t.m0[id])
let id_c2 = abs(@m.x1.xmc2t.m0[id])
let ratio_t1 = id_t1 / id_loc
let ratio_2r = id_2r / id_loc
let ratio_c1 = id_c1 / id_loc
let ratio_c2 = id_c2 / id_loc
let vpb = v(x1.pb)
let vt1 = v(x1.t1)
let vout_cm = 0.5*(v(outp)+v(outn))
print id_loc id_t1 ratio_t1 ratio_2r ratio_c1 ratio_c2 vpb vt1 vout_cm
ac dec 20 100k 100meg
let zt = mag((v(outp)-v(outn))/1u)
meas ac zt_4m find zt at=4.092meg
print zt_4m
quit
.endc
.end
"""
            jobs.append((f"tia2_dc_{mode}_{cname}", deck_dc))

            # CMFB2 STB
            sub_c2 = []
            for ln in sub_m.splitlines():
                if ln.lower().startswith("xmc2a "):
                    ln = ln.replace(" ocm ", " ocm_g ")
                sub_c2.append(ln)
            sub_c2.insert(-1, "LBRK ocm ocm_g 1g")
            sub_c2.insert(-1, "CBRK ocm_g ocm_inj 1g")
            sub_c2.insert(-1, "VINJ ocm_inj 0 dc 0 ac 1")
            deck_c2 = f"""* TIA CMFB2 {mode} {cname}
{inc_models(mos, pas)}
{chr(10).join(sub_c2)}
VDD vdd 0 {vdd}
IREF vdd iref 50u
VVCM vcm 0 0.80
X1 inp inn iref vcm outp outn vdd 0 tia_if
.temp {temp}
.control
set num_threads=1
ac dec 40 1k 1g
let lg = -v(x1.ocm)
let lgdb = db(lg)
let lgph = 180/pi*cph(lg)
meas ac dcg find lgdb at=1k
meas ac ugf when lgdb=0 fall=1
meas ac ph_ugf find lgph when lgdb=0 fall=1
let pm = 180 + ph_ugf
print dcg ugf pm
quit
.endc
.end
"""
            jobs.append((f"tia2_cm2_{mode}_{cname}", deck_c2))

            # CMFB1 STB
            sub_c1 = []
            for ln in sub_m.splitlines():
                if ln.lower().startswith("xmc1a "):
                    ln = ln.replace(" s1cm ", " s1cm_g ")
                sub_c1.append(ln)
            sub_c1.insert(-1, "LBRK s1cm s1cm_g 1g")
            sub_c1.insert(-1, "CBRK s1cm_g s1cm_inj 1g")
            sub_c1.insert(-1, "VINJ s1cm_inj 0 dc 0 ac 1")
            deck_c1 = f"""* TIA CMFB1 {mode} {cname}
{inc_models(mos, pas)}
{chr(10).join(sub_c1)}
VDD vdd 0 {vdd}
IREF vdd iref 50u
VVCM vcm 0 0.80
X1 inp inn iref vcm outp outn vdd 0 tia_if
.temp {temp}
.control
set num_threads=1
ac dec 40 1k 1g
let lg = -v(x1.s1cm)
let lgdb = db(lg)
let lgph = 180/pi*cph(lg)
meas ac dcg find lgdb at=1k
meas ac ugf when lgdb=0 fall=1
meas ac ph_ugf find lgph when lgdb=0 fall=1
let pm = 180 + ph_ugf
print dcg ugf pm
quit
.endc
.end
"""
            jobs.append((f"tia2_cm1_{mode}_{cname}", deck_c1))
    return jobs

# 3. BGR_BIAS exact Vbg & Vcm trim on latest netlist
def test_bgr():
    sub = extract_subckt("bgr_bias")
    lines = []
    for ln in sub.splitlines():
        low = ln.lower()
        if any(low.startswith(p) for p in [
            "xmp1 ", "xmp2 ", "xmot ", "xmp_s2 ", "xmpv1 ", "xmpv2 ", "xmpd_"
        ]):
            ln = re.sub(r"\bW=32u\b", "W=64u", ln)
            ln = re.sub(r"\bnf=4\b", "nf=8", ln)
        elif low.startswith("xmp_mon "):
            ln = re.sub(r"\bW=16u\b", "W=32u", ln)
            ln = re.sub(r"\bnf=2\b", "nf=4", ln)
        elif low.startswith("xmp_cb "):
            ln = re.sub(r"\bW=2\.5u\b", "W=2u", ln)
        elif low.startswith("xr1 ") or low.startswith("xr1_dum"):
            ln = re.sub(r"r_length=5\.8u", "r_length=6.1u", ln)
        elif low.startswith("xrvbg "):
            ln = re.sub(r"r_length=51u", "r_length=52.0u", ln)
        elif low.startswith("xrvcm "):
            ln = re.sub(r"r_length=33\.4u", "r_length=34.0u", ln)
        lines.append(ln)
    sub_m = "\n".join(lines)
    deck_tc = f"""* BGR2 TC
{inc_models("typical", "typical")}
{sub_m}
VDD vdd 0 3.3
X1 ilna igm itia icbpf ivga ivco icp iaux vcm vbg vdd 0 bgr_bias
VILNA ilna 0 1.0
VIGM igm 0 1.0
VITIA itia 0 1.0
VICBPF icbpf 0 1.0
VIVGA ivga 0 1.0
VIVCO ivco 0 1.0
VICP icp 0 1.0
VIAUX iaux 0 1.0
.control
set num_threads=1
dc temp -40 125 5
let vmax = vecmax(v(vbg))
let vmin = vecmin(v(vbg))
meas dc vbg27 find v(vbg) at=27
meas dc vcm27 find v(vcm) at=27
let tc_ppm = (vmax - vmin) / vbg27 / 165 * 1e6
print vbg27 vcm27 vmax vmin tc_ppm
quit
.endc
.end
"""
    return [("bgr2_tc_tt", deck_tc)]

all_jobs = test_rf_gm() + test_tia() + test_bgr()
print(f"Running {len(all_jobs)} ngspice simulations...")
results = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    for tag, rc, out in ex.map(lambda x: run_ng(*x), all_jobs):
        results[tag] = (rc, parse_vals(out), out)

print("\n=== 1. RF_GM (RM_P/N sweep, latest gmfix netlist) ===")
for rm_l in ["4u", "5u", "6u", "7u", "10u"]:
    rf = results[f"rfgm2_rf_{rm_l}"][1]
    pms = []
    for c in ["tt27", "ttm40", "ss85", "ffm40"]:
        v = results[f"rfgm2_stb_{rm_l}_{c}"][1]
        pms.append(f"{c}:PM={v.get('pm', -999):.1f}deg")
    print(f"  RM={rm_l:>3s}: Gain@1.575G={rf.get('gain_1575',-99):.2f}dB, Gm={rf.get('gm_1575',0):.2f}mS | " + "  ".join(pms))

print("\n=== 2. TIA_IF (OLD L=2u/1u mixed vs NEW L=1u matched) ===")
for mode in ["old", "new"]:
    print(f"  -- {mode.upper()} --")
    for c in ["tt27", "ss85", "ffm40", "fs27", "sf27"]:
        dc = results[f"tia2_dc_{mode}_{c}"][1]
        c1 = results[f"tia2_cm1_{mode}_{c}"][1]
        c2 = results[f"tia2_cm2_{mode}_{c}"][1]
        print(f"    {c:5s}: Id_loc={dc.get('id_loc',0)*1e6:.1f}u Id_t1={dc.get('id_t1',0)*1e6:.0f}u (ratio={dc.get('ratio_t1',0):.2f}/32) 2R={dc.get('ratio_2r',0):.2f} C1={dc.get('ratio_c1',0):.2f} C2={dc.get('ratio_c2',0):.2f} | Zt={dc.get('zt_4m',0)/1e3:.2f}k | CM1_PM={c1.get('pm',-99):.1f} CM2_PM={c2.get('pm',-99):.1f}")

print("\n=== 3. BGR_BIAS (latest netlist, W=64u nf=8, R1=6.1u, RVBG=52u, RVCM=34u) ===")
tc = results["bgr2_tc_tt"][1]
print(f"  TT27: Vbg={tc.get('vbg27',0):.4f}V, Vcm={tc.get('vcm27',0):.4f}V, range=[{tc.get('vmin',0):.4f}..{tc.get('vmax',0):.4f}]V, TC={tc.get('tc_ppm',0):.1f} ppm/C")
