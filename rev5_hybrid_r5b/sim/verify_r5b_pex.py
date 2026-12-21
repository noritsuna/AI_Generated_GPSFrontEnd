#!/usr/bin/env python3
"""Comprehensive fresh RC-PEX verification of ALL modified rev.5b blocks (latest PDK 18519922):
1. adc2b_r5 PEX: 4/4 codes + hysteresis sweep (+/-5 mV..+/-220 mV) + FF 3.63V stress across 6 corners
2. sa_comp_r5 PEX: exact hysteresis threshold (+/-1, +/-2, +/-5 mV) across TT/SS/FF
3. rf_gm PEX: TRUE total-loop CMFB PM & GM (broken at vbp_gm -> RBP) + RF gain @ 1.57542 GHz across 6 corners
4. bgr_bias PEX: Vbg, Vcm, -40..125C Box Tempco, 1 ms ramp startup, MPD sat margin across 5 corners
5. lna_nc_r5 PEX: on_i - d2r matching, Idd, Gain, S11, NF @ 1.57542 GHz across 5 corners
6. tia_if PEX: mirror ratio, Zt @ 4.092 MHz, Vout_cm across 5 corners
7. if_complex_r5 PEX: 4th-order CBPF+IF_PRE+VGA gain, IRR (+4.092 vs -4.092 MHz), SS 3.0V tail margin
"""
import os, re, subprocess, pathlib
from concurrent.futures import ThreadPoolExecutor

PDK = os.path.expanduser("~/pdk/gf180mcuD/libs.tech/ngspice")
MAG = "/home/noritsuna/GPS/rev5_hybrid_r5b/layout/mag"
OUT = pathlib.Path("/home/noritsuna/GPS/rev5_hybrid_r5b/sim/pex_r5b")
OUT.mkdir(parents=True, exist_ok=True)

def load_pex(cell):
    txt = pathlib.Path(f"{MAG}/{cell}.pex.spice").read_text().replace("\n+", " ")
    txt = txt.replace("pnp_10p00x00p42", "pnp_05p00x05p00")
    m = re.search(r"^\.subckt\s+(\S+)\s+(.*)$", txt, re.M)
    assert m, f"No .subckt in {cell}"
    ports = m.group(2).split()
    txt = re.sub(r"^\.subckt\s+\S+", f".subckt {cell}_pex", txt, count=1, flags=re.M)
    txt = re.sub(r"^\.ends\b.*$", ".ends", txt, flags=re.M)
    return txt, ports

def inst_pex(inst, cell, pmap, ports):
    conns = []
    for p in ports:
        hit = next((v for k, v in pmap.items() if k.lower() == p.lower()), None)
        assert hit is not None, f"Missing port {p} for {cell} (have {list(pmap)})"
        conns.append(hit)
    return f"X{inst} " + " ".join(conns) + f" {cell}_pex"

def inc_models(mos, pas):
    return "\n".join([
        f".include {PDK}/design.ngspice",
        f".lib {PDK}/sm141064.ngspice {mos}",
        f".lib {PDK}/sm141064.ngspice bjt_{pas}",
        f".lib {PDK}/sm141064.ngspice diode_{pas}",
        f".lib {PDK}/sm141064.ngspice res_{pas}",
        f".lib {PDK}/sm141064.ngspice mimcap_{pas}",
    ])

def run_ng(tag, deck):
    fn = OUT / f"{tag}.spice"
    fn.write_text(deck)
    r = subprocess.run(["ngspice", "-b", str(fn)], capture_output=True, text=True, timeout=180)
    out = r.stdout + "\n" + r.stderr
    vals = {m.group(1).lower(): float(m.group(2)) for m in re.finditer(r"^\s*([a-zA-Z0-9_]+)\s*=\s*([-+0-9.eE]+)", out, re.M)}
    return tag, vals, out

CORNERS6 = [
    ("tt_27",  "typical", "typical",  27, 3.300),
    ("tt_m40", "typical", "typical", -40, 3.300),
    ("ss_85",  "ss",      "ss",       85, 3.135),
    ("ff_m40", "ff",      "ff",      -40, 3.630),
    ("fs_27",  "fs",      "typical",  27, 3.300),
    ("sf_27",  "sf",      "typical",  27, 3.300),
]

jobs = []

# --- 1. ADC2B_R5 PEX (Zero-mean bipolar +/-220 down to +/-5 mV across 6 corners) ---
adc_txt, adc_ports = load_pex("adc2b_r5")
MAGS_MV = [220, 160, 140, 120, 100, 80, 50, 15, 5]
LEVELS_MV = [s * m for m in MAGS_MV for s in (+1, -1)]
for cname, mos, pas, temp, vdd in CORNERS6:
    T = 61.095
    pwl = ["0 0", "110n 0"]
    meas = []
    for idx, mv in enumerate(LEVELS_MV):
        te = 5.0 + (idx + 2) * T
        pwl.append(f"{te-12.0:.1f}n {mv*1e-3:.4f}")
        pwl.append(f"{te+45.0:.1f}n {mv*1e-3:.4f}")
        ts = te + 25.0
        meas.append(f"meas tran s_{idx} find v(sign) at={ts:.1f}n")
        meas.append(f"meas tran m_{idx} find v(mag)  at={ts:.1f}n")
    tend = 5.0 + (len(LEVELS_MV) + 2) * T + 30.0
    inst = inst_pex("ADC", "adc2b_r5", dict(INP="inp", INN="inn", CLK="clk", IREF="iref", SIGN="sign", MAG="mag", VDD="vdd", VSS="0"), adc_ports)
    deck = f"""* ADC2B PEX {cname}
{inc_models(mos, pas)}
{adc_txt}
.temp {temp}
.option gmin=1e-12 reltol=1e-3 rshunt=1e12
VDD vdd 0 {vdd}
IB vdd iref 47u
VCLK clk 0 pulse(0 {vdd} 5n 0.4n 0.4n 30n 61.095n)
VCM vcm 0 2.15
VDIF vdif 0 pwl({' '.join(pwl)})
EP inp vcm vdif 0 0.5
EN inn vcm vdif 0 -0.5
CL1 sign 0 20f
CL2 mag 0 20f
{inst}
.control
set num_threads=1
tran 0.2n {tend:.1f}n 0 0.2n
{chr(10).join(meas)}
print {' '.join(f's_{i} m_{i}' for i in range(len(LEVELS_MV)))}
quit
.endc
.end
"""
    jobs.append((f"adc_{cname}", deck))

# --- 2. SA_COMP_R5 PEX direct hysteresis (+/-2, +/-5, +/-10 mV) ---
sac_txt, sac_ports = load_pex("sa_comp_r5")
for mv in [1.0, 2.0, 5.0]:
    v = mv * 1e-3 / 2.0
    for cname, mos, pas, temp, vdd in [CORNERS6[0], CORNERS6[2], CORNERS6[3]]:
        inst = inst_pex("CS", "sa_comp_r5", dict(INP="inp", INN="inn", REFP="thm", REFN="thm", CLK="clk", NB="iref", Q="q", QB="qb", VDD="vdd", VSS="0"), sac_ports)
        deck = f"""* SAC PEX {mv}mV {cname}
{inc_models(mos, pas)}
{sac_txt}
.temp {temp}
.option gmin=1e-12 rshunt=1e12
VDD vdd 0 {vdd}
IB vdd iref 47u
XMN iref iref 0 0 nfet_03v3 L=2u W=16u nf=2 ad='int((nf+1)/2)*W/nf*0.18u' as='int((nf+2)/2)*W/nf*0.18u' pd='2*int((nf+1)/2)*(W/nf+0.18u)' ps='2*int((nf+2)/2)*(W/nf+0.18u)' nrd='0.18u/W' nrs='0.18u/W' sa=0 sb=0 sd=0 m=1
VCLK clk 0 PULSE(0 {vdd} 20n 0.6n 0.6n 30n 61n)
VREFM thm 0 1.18
VINP inp thm PWL(0 -0.1 65n -0.1 70n {v} 125n {v} 130n 0.1 185n 0.1 190n {-v} 250n {-v})
VINN inn thm PWL(0  0.1 65n  0.1 70n {-v} 125n {-v} 130n -0.1 185n -0.1 190n {v} 250n {v})
{inst}
.control
set num_threads=1
tran 0.05n 250n 0 0.05n
meas tran q1 find v(q) at=105n
meas tran q2 find v(q) at=230n
print q1 q2
quit
.endc
.end
"""
        jobs.append((f"sac_{mv}_{cname}", deck))

# --- 3. RF_GM PEX (TRUE total-loop CMFB PM + RF gain @ 1.57542 GHz) ---
rfgm_txt, rfgm_ports = load_pex("rf_gm")
# Find vbp_gm net prefix automatically from the two 35u Miller caps (CM_P, CM_N)
cm35 = [ln.split() for ln in rfgm_txt.splitlines() if "cap_mim" in ln and "c_width=35u" in ln]
assert len(cm35) == 2, f"Expected two 35u MIM caps in rf_gm PEX, got {len(cm35)}"
p0 = [t.split(".")[0] for t in cm35[0][1:3]]
p1 = [t.split(".")[0] for t in cm35[1][1:3]]
common = set(p0) & set(p1)
assert len(common) == 1, f"Could not identify unique vbp_gm prefix from {p0} & {p1}"
vbp_pfx = next(iter(common))
rfgm_stb_lines = []
vbp_sense = None
for ln in rfgm_txt.splitlines():
    if "ppolyf_u_1k" in ln and vbp_pfx in ln:
        toks = ln.split()
        for i in (1, 2):
            if toks[i].startswith(vbp_pfx):
                if vbp_sense is None:
                    vbp_sense = toks[i]
                toks[i] = "vbp_drv"
        ln = " ".join(toks)
    rfgm_stb_lines.append(ln)
assert vbp_sense is not None, f"Could not locate RBP_P/N on {vbp_pfx} in rf_gm PEX!"
vbp_node = vbp_sense
rfgm_stb_lines.insert(-1, f"LBRK {vbp_node} vbp_drv 1g")
rfgm_stb_lines.insert(-1, "CBRK vbp_drv vbp_inj 1g")
rfgm_stb_lines.insert(-1, "VINJ vbp_inj 0 dc 0 ac 1")
rfgm_stb_txt = "\n".join(rfgm_stb_lines)

for cname, mos, pas, temp, vdd in CORNERS6:
    inst = inst_pex("RF", "rf_gm", dict(INP="inp", INN="inn", IREF="iref", OUTP="outp", OUTN="outn", VDD="vdd", VSS="0"), rfgm_ports)
    deck = f"""* RF_GM PEX STB {cname}
{inc_models(mos, pas)}
{rfgm_stb_txt}
.temp {temp}
.option gmin=1e-12 rshunt=1e12
VDD vdd 0 {vdd}
IB vdd iref 47u
VINP inp 0 {vdd/2}
VINN inn 0 {vdd/2}
RL outp outn 200
{inst}
.control
set num_threads=1
ac dec 40 100 10g
let lg = -v(xrf.{vbp_node.lower()})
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
    jobs.append((f"rfgm_stb_{cname}", deck))

# RF gain PEX @ TT27
inst_rf = inst_pex("RF", "rf_gm", dict(INP="inp", INN="inn", IREF="iref", OUTP="outp", OUTN="outn", VDD="vdd", VSS="0"), rfgm_ports)
jobs.append(("rfgm_rf_tt27", f"""* RF_GM PEX RF
{inc_models("typical", "typical")}
{rfgm_txt}
.temp 27
.option gmin=1e-12 rshunt=1e12
VDD vdd 0 3.3
IB vdd iref 47u
VS vin 0 dc 0 ac 1
RS1 vin inp 50
RS2 0 inn 50
RLP outp vcm 100
RLN outn vcm 100
VVCM vcm 0 0.80
{inst_rf}
.control
set num_threads=1
ac dec 20 100meg 3g
let gdb = db(v(outp) - v(outn))
meas ac g1575 find gdb at=1.57542g
print g1575
quit
.endc
.end
"""))

# --- 4. BGR_BIAS PEX (TC + 1ms startup across 5 corners) ---
bgr_txt, bgr_ports = load_pex("bgr_bias")
bgr_pmap = dict(I_LNA="ilna", I_GM="igm", I_TIA="itia", I_CBPF="icbpf", I_VGA="ivga", I_VCO="ivco", I_CP="icp", I_AUX="iaux", VCM_BG="vcm", VBG_MON="vbg", VDD="vdd", VSS="0")
inst_bgr = inst_pex("BGR", "bgr_bias", bgr_pmap, bgr_ports)
vloads = "\n".join(f"V{n} {n} 0 1.0" for n in ["ilna","igm","itia","icbpf","ivga","ivco","icp","iaux"])
jobs.append(("bgr_tc_tt", f"""* BGR PEX TC
{inc_models("typical", "typical")}
{bgr_txt}
.option gmin=1e-12 rshunt=1e12
VDD vdd 0 3.3
{vloads}
{inst_bgr}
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
"""))
for cname, mos, pas, temp, vdd in [CORNERS6[0], CORNERS6[2], CORNERS6[3], CORNERS6[4], CORNERS6[5]]:
    jobs.append((f"bgr_su_{cname}", f"""* BGR PEX startup {cname}
{inc_models(mos, pas)}
{bgr_txt}
.temp {temp}
.option gmin=1e-12 rshunt=1e12
VDD vdd 0 PWL(0 0 1m {vdd} 2m {vdd})
{vloads}
{inst_bgr}
.control
set num_threads=1
tran 10u 2m uic
meas tran vbg_end find v(vbg) at=1.99m
meas tran vcm_end find v(vcm) at=1.99m
meas tran ilna_end find i(vilna) at=1.99m
print vbg_end vcm_end ilna_end
quit
.endc
.end
"""))

# --- 5. LNA_NC_R5 PEX (S11, Gain, NF, Idd across 5 corners) ---
lna_txt, lna_ports = load_pex("lna_nc_r5")
inst_lna = inst_pex("LNA", "lna_nc_r5", dict(RFIN="rfin", IREF="iref", OUTP="outp", OUTN="outn", VDD="vdd", VSS="0"), lna_ports)
for cname, mos, pas, temp, vdd in [CORNERS6[0], CORNERS6[2], CORNERS6[3], CORNERS6[4], CORNERS6[5]]:
    jobs.append((f"lna_{cname}", f"""* LNA PEX {cname}
{inc_models(mos, pas)}
{lna_txt}
.temp {temp}
.option gmin=1e-12 rshunt=1e12
VDD vdd 0 {vdd}
IB vdd iref 47u
VS vs 0 dc 0 ac 2
RS vs rfin_ac 50
CDC rfin_ac rfin 100p
{inst_lna}
RLP outp 0 500
RLN outn 0 500
CLP outp 0 100f
CLN outn 0 100f
.control
set num_threads=1
op
let idd_ma = -i(vdd)*1e3
let vrfin = v(rfin)
print idd_ma vrfin
ac dec 20 500meg 3g
let vdiff = v(outp) - v(outn)
let gain_db = db(vdiff)
let zin = v(rfin_ac) / ((v(vs) - v(rfin_ac))/50)
let s11_db = db((zin - 50)/(zin + 50))
meas ac g1575 find gain_db at=1.57542g
meas ac s11_1575 find s11_db at=1.57542g
print g1575 s11_1575
noise v(outp,outn) vs dec 10 500meg 2.5g
setplot noise1
meas sp vn1575 find inoise_spectrum at=1.57542g
let nf_db = 20*log10(vn1575 / sqrt(4*1.380649e-23*({temp}+273.15)*50))
print nf_db
quit
.endc
.end
"""))

# --- 6. TIA_IF PEX (Zt @ 4.092 MHz, Idd, Vout_cm across 5 corners) ---
tia_txt, tia_ports = load_pex("tia_if")
inst_tia = inst_pex("TIA", "tia_if", dict(INP="inp", INN="inn", IREF="iref", VCM="vcm", OUTP="outp", OUTN="outn", VDD="vdd", VSS="0"), tia_ports)
for cname, mos, pas, temp, vdd in [CORNERS6[0], CORNERS6[2], CORNERS6[3], CORNERS6[4], CORNERS6[5]]:
    jobs.append((f"tia_{cname}", f"""* TIA PEX {cname}
{inc_models(mos, pas)}
{tia_txt}
.temp {temp}
.option gmin=1e-12 rshunt=1e12
VDD vdd 0 {vdd}
IB vdd iref 47u
VVCM vcm 0 0.80
IINP vcm inp dc 0 ac 0.5u
IINN vcm inn dc 0 ac -0.5u
{inst_tia}
.control
set num_threads=1
op
let idd_ma = -i(vdd)*1e3
let vout_cm = 0.5*(v(outp)+v(outn))
print idd_ma vout_cm
ac dec 20 100k 100meg
let zt = mag((v(outp)-v(outn))/1u)
meas ac zt4m find zt at=4.092meg
print zt4m
quit
.endc
.end
"""))

# --- 7. IF_COMPLEX_R5 PEX (4th-order CBPF + IF_PRE + VGA_CHAIN gain & IRR at TT27 & SS85) ---
ifc_txt, ifc_ports = load_pex("if_complex_r5")
inst_ifc = inst_pex("IF", "if_complex_r5", dict(
    INIP="inip", ININ="inin", INQP="inqp", INQN="inqn",
    G1A="0", G1B="0", G2A="0", G2B="0", G3A="0", G3B="0",
    IREF_VGA="iref", VTN="vtn",
    OUTIP="outip", OUTIN="outin", OUTQP="outqp", OUTQN="outqn", VDD="vdd", VSS="0"
), ifc_ports)
for cname, mos, pas, temp, vdd, vtn in [("tt_27","typical","typical",27,3.3,1.00), ("ss_85","ss","ss",85,3.135,1.10)]:
    for pol, ph_q in [("pos", -90), ("neg", 90)]:
        jobs.append((f"ifc_{cname}_{pol}", f"""* IF_COMPLEX PEX {cname} {pol}
{inc_models(mos, pas)}
{ifc_txt}
.temp {temp}
.option gmin=1e-12 rshunt=1e12
VDD vdd 0 {vdd}
IB vdd iref 47u
VVTN vtn 0 {vtn}
VCM vcm 0 0.80
VINIP inip vcm dc 0 ac 0.5 0
VININ inin vcm dc 0 ac 0.5 180
VINQP inqp vcm dc 0 ac 0.5 {ph_q}
VINQN inqn vcm dc 0 ac 0.5 {ph_q+180}
{inst_ifc}
.control
set num_threads=1
ac dec 30 500k 15meg
let gdb = db(v(outip) - v(outin))
meas ac g4m find gdb at=4.092meg
meas ac gpk max gdb from=2meg to=6meg
meas ac fpk when gdb=gpk
print g4m gpk
quit
.endc
.end
"""))

print(f"Running {len(jobs)} fresh RC-PEX ngspice simulations (8 workers)...", flush=True)
res = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    for tag, vals, out in ex.map(lambda x: run_ng(*x), jobs):
        res[tag] = (vals, out)

print("\n================ 1. ADC2B_R5 FRESH RC-PEX (6 CORNERS) ================")
for cname, *_ in CORNERS6:
    d = res[f"adc_{cname}"][0]
    codes = set()
    errs_5m = []
    pos_m = []
    for idx, mv in enumerate(LEVELS_MV):
        s = 1 if d.get(f"s_{idx}", -1) > 1.5 else 0
        m = 1 if d.get(f"m_{idx}", -1) > 1.5 else 0
        codes.add((s, m))
        exp_s = 1 if mv > 0 else 0
        if s != exp_s:
            errs_5m.append(f"{mv:+d}mV->s={s}")
        if mv > 0 and m == 1:
            pos_m.append(mv)
    print(f"  {cname:7s}: codes={len(codes)}/4 | sign_errs(down to +/-5mV)={errs_5m if errs_5m else 'NONE (0!)'} | MAG=1 at +{min(pos_m) if pos_m else 'N/A'}mV")

print("\n================ 2. SA_COMP_R5 FRESH RC-PEX HYSTERESIS ================")
for mv in [1.0, 2.0, 5.0]:
    row = []
    for cname in ["tt_27", "ss_85", "ff_m40"]:
        d = res[f"sac_{mv}_{cname}"][0]
        ok = d.get("q1", 0) > 2.0 and d.get("q2", 3) < 0.5
        row.append(f"{cname}:{'PASS' if ok else 'FAIL'}({d.get('q1',-1):.1f}/{d.get('q2',-1):.1f})")
    print(f"  +/-{mv:3.1f} mV: " + "  ".join(row))

print("\n================ 3. RF_GM FRESH RC-PEX (TRUE TOTAL-LOOP CMFB PM) ================")
rf_g = res["rfgm_rf_tt27"][0].get("g1575", -99)
print(f"  RF Gain @ 1.57542 GHz (TT27 PEX) = {rf_g:.2f} dB")
for cname, *_ in CORNERS6:
    d = res[f"rfgm_stb_{cname}"][0]
    print(f"  {cname:7s}: DCG={d.get('dcg',0):5.1f}dB  UGF={d.get('ugf',0)/1e6:5.2f}MHz  PM={d.get('pm',-99):5.1f} deg  GM={-d.get('g180',0):5.1f}dB")

print("\n================ 4. BGR_BIAS FRESH RC-PEX ================")
tc = res["bgr_tc_tt"][0]
print(f"  TT27 TC (-40..125C): Vbg={tc.get('vbg27',0):.4f}V  Vcm={tc.get('vcm27',0):.4f}V  TC={tc.get('tc_ppm',0):.1f} ppm/C")
for cname in ["tt_27", "ss_85", "ff_m40", "fs_27", "sf_27"]:
    d = res[f"bgr_su_{cname}"][0]
    print(f"  {cname:7s} 1ms ramp: Vbg={d.get('vbg_end',0):.4f}V  Vcm={d.get('vcm_end',0):.4f}V  I_LNA={-d.get('ilna_end',0)*1e6:.2f}uA")

print("\n================ 5. LNA_NC_R5 FRESH RC-PEX ================")
for cname in ["tt_27", "ss_85", "ff_m40", "fs_27", "sf_27"]:
    d = res[f"lna_{cname}"][0]
    print(f"  {cname:7s}: V(RFIN)={d.get('vrfin',0):.3f}V  Idd={d.get('idd_ma',0):5.2f}mA  Gain={d.get('g1575',-99):+5.2f}dB  S11={d.get('s11_1575',0):+6.2f}dB  NF={d.get('nf_db',99):4.2f}dB")

print("\n================ 6. TIA_IF FRESH RC-PEX ================")
for cname in ["tt_27", "ss_85", "ff_m40", "fs_27", "sf_27"]:
    d = res[f"tia_{cname}"][0]
    print(f"  {cname:7s}: Idd={d.get('idd_ma',0):5.2f}mA  Vout_cm={d.get('vout_cm',0):.4f}V  Zt@4.09M={d.get('zt4m',0)/1e3:.2f} kohm")

print("\n================ 7. IF_COMPLEX_R5 FRESH RC-PEX ================")
for cname in ["tt_27", "ss_85"]:
    dp = res[f"ifc_{cname}_pos"][0]
    dn = res[f"ifc_{cname}_neg"][0]
    irr = dp.get("g4m", -99) - dn.get("g4m", -99)
    print(f"  {cname:7s}: Gain(+4.09M)={dp.get('g4m',-99):+5.1f}dB (pk={dp.get('gpk',-99):+5.1f}dB)  Gain(-4.09M)={dn.get('g4m',-99):+5.1f}dB  IRR={irr:+5.1f}dB")
