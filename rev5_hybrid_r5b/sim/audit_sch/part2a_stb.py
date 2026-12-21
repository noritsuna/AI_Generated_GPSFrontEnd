#!/usr/bin/env python3
"""Part 2A: Textbook loop stability (open-loop AC PM/GM/UGBW) for ALL 11 analog feedback loops,
plus LNA RFIN DC-short vs AC-coupled RF test, CP UP/DN mismatch sweep, VC_WIN thresholds,
and BGR PSRR + Tempco across TT/SS/FF/FS/SF using latest PDK."""
import os, re, math, subprocess, json, pathlib

MODELS_DIR = os.path.expanduser("~/pdk/gf180mcuD/libs.tech/ngspice")
NETLIST = "/home/noritsuna/GPS/rev5_hybrid_r5b/sim/netlist/gnss_afe_analog_r5.ref.spice"
OUT_DIR = pathlib.Path("/home/noritsuna/GPS/rev5_hybrid_r5b/sim/audit_sch/part2a")
OUT_DIR.mkdir(parents=True, exist_ok=True)

CORNERS = [
    ("tt_27",  "typical", "typical",  27, 3.300),
    ("tt_m40", "typical", "typical", -40, 3.300),
    ("ss_85",  "ss",      "ss",       85, 3.135),
    ("ff_m40", "ff",      "ff",      -40, 3.465),
    ("fs_27",  "fs",      "typical",  27, 3.300),
    ("sf_27",  "sf",      "typical",  27, 3.300),
]

REF_TXT = pathlib.Path(NETLIST).read_text()

def get_subckt(name):
    m = re.search(rf"(^\.subckt {name}\b.*?^\.ends)", REF_TXT, re.M | re.S)
    assert m, f"Missing subckt {name}"
    return m.group(1)

def lib_hdr(mos, pas, temp):
    return f""".include {MODELS_DIR}/design.ngspice
.lib {MODELS_DIR}/sm141064.ngspice {mos}
.lib {MODELS_DIR}/sm141064.ngspice bjt_{pas}
.lib {MODELS_DIR}/sm141064.ngspice diode_{pas}
.lib {MODELS_DIR}/sm141064.ngspice res_{pas}
.lib {MODELS_DIR}/sm141064.ngspice mimcap_{pas}
.temp {temp}
.option gmin=1e-12 reltol=1e-4
"""

def run_ng(name, deck):
    sp = OUT_DIR / f"{name}.spice"
    log = OUT_DIR / f"{name}.log"
    sp.write_text(deck)
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "1"
    subprocess.run(["ngspice", "-b", "-o", str(log), str(sp)], env=env, capture_output=True, text=True, timeout=30)
    return log.read_text()

def parse_ac_table(txt, marker="===AC==="):
    pts = []
    in_tbl = False
    for ln in txt.splitlines():
        if marker in ln:
            in_tbl = True; continue
        if not in_tbl: continue
        toks = ln.strip().split()
        if len(toks) >= 4 and re.match(r"^\d+$", toks[0]):
            try:
                f = float(toks[1])
                re_v = float(toks[2].rstrip(","))
                im_v = float(toks[3].rstrip(","))
                pts.append((f, complex(re_v, im_v)))
            except ValueError:
                pass
    return pts

def analyze_loop(pts):
    if len(pts) < 5:
        return None
    sign = -1.0 if pts[0][1].real < 0 else 1.0
    freqs = [p[0] for p in pts]
    mags_db = [20.0 * math.log10(max(abs(sign * p[1]), 1e-30)) for p in pts]
    phs = []
    prev = math.degrees(math.atan2((sign * pts[0][1]).imag, (sign * pts[0][1]).real))
    phs.append(prev)
    for _, z in pts[1:]:
        ang = math.degrees(math.atan2((sign * z).imag, (sign * z).real))
        while ang - prev > 180.0: ang -= 360.0
        while ang - prev < -180.0: ang += 360.0
        phs.append(ang)
        prev = ang

    dc_gain = mags_db[0]
    ugbw = None
    pm = None
    for i in range(len(freqs) - 1):
        if mags_db[i] >= 0.0 and mags_db[i+1] < 0.0:
            t = (0.0 - mags_db[i]) / (mags_db[i+1] - mags_db[i])
            ugbw = freqs[i] * ((freqs[i+1]/freqs[i]) ** t)
            ph_at_0 = phs[i] + t * (phs[i+1] - phs[i])
            pm = 180.0 + ph_at_0
            break
    gm = None
    f_180 = None
    for i in range(len(freqs) - 1):
        if phs[i] >= -180.0 and phs[i+1] < -180.0:
            t = (-180.0 - phs[i]) / (phs[i+1] - phs[i])
            f_180 = freqs[i] * ((freqs[i+1]/freqs[i]) ** t)
            mag_at_180 = mags_db[i] + t * (mags_db[i+1] - mags_db[i])
            gm = -mag_at_180
            break
    return {"dc_dB": round(dc_gain, 1), "ugbw_MHz": round(ugbw/1e6, 3) if ugbw else None,
            "pm_deg": round(pm, 1) if pm is not None else None,
            "gm_dB": round(gm, 1) if gm is not None else None,
            "f180_MHz": round(f_180/1e6, 2) if f_180 else None}

def make_broken_subckt(name, repl_pairs, extra_lines):
    s = get_subckt(name)
    s = re.sub(rf"^\.subckt {name}\b", f".subckt {name}_stb", s, count=1, flags=re.M)
    for old, new in repl_pairs:
        assert old in s, f"Pattern not found in {name}: {old}"
        s = s.replace(old, new)
    s = re.sub(r"^\.ends\b.*$", extra_lines + "\n.ends", s, count=1, flags=re.M)
    return s

def stb_deck(tag, mos, pas, temp, vdd, body, ret_expr):
    return f"""* STB {tag}
{lib_hdr(mos, pas, temp)}
{body}
.control
set num_threads=1
set width=250
ac dec 25 1 1g
echo "===AC==="
print {ret_expr}
quit
.endc
.end
"""

# ----------------------------------------------------------------------
# 1. LOOP STABILITY SUITE (ALL 11 LOOPS x 6 CORNERS)
# ----------------------------------------------------------------------
print("==================== 1. FEEDBACK LOOP STABILITY (STB) ====================")
stb_results = {}

bgr_stb_sub = get_subckt("bgr_bias")
bgr_stb_sub = re.sub(r"^\.subckt bgr_bias\b", ".subckt bgr_bias_stb", bgr_stb_sub, count=1, flags=re.M)
for dev in ("XMP1 p1 ", "XMP2 p2 ", "XMOT ot ", "XMPV1 pv1 ", "XMPV2 pv2 ", "XMP_MON nb_mon ",
            "XMPD_0 pd0 ", "XMPD_1 pd1 ", "XMPD_2 pd2 ", "XMPD_3 pd3 ", "XMPD_4 pd4 ", "XMPD_5 pd5 ", "XMPD_6 pd6 ", "XMPD_7 pd7 "):
    bgr_stb_sub = bgr_stb_sub.replace(dev + "pb_bg ", dev + "pb_inj ")
bgr_stb_sub = re.sub(r"^\.ends\b.*$", "L_BRK pb_bg pb_inj 1k\nC_BRK pb_inj vac_in 1k\nVAC vac_in 0 dc 0 ac 1\n.ends", bgr_stb_sub, count=1, flags=re.M)

lna_stb_sub = make_broken_subckt("lna_nc_r5",
    [("XM2R d2r vb2 VSS VSS", "XM2R d2r vb2_inj VSS VSS")],
    "L_BRK vb2 vb2_inj 1k\nC_BRK vb2_inj vac_in 1k\nVAC vac_in 0 dc 0 ac 1")

rfgm_stb_sub = make_broken_subckt("rf_gm",
    [("XMCM1 cmoa vcm_o cmt VSS", "XMCM1 cmoa vcm_inj cmt VSS")],
    "L_BRK vcm_o vcm_inj 1k\nC_BRK vcm_inj vac_in 1k\nVAC vac_in 0 dc 0 ac 1")

tia_dm_sub = make_broken_subckt("tia_if",
    [("XM1P s1n INP t1 VDD", "XM1P s1n inp_inj t1 VDD"),
     ("XM1N s1p INN t1 VDD", "XM1N s1p inn_inj t1 VDD")],
    "L_BP INP inp_inj 1k\nL_BN INN inn_inj 1k\nC_BP inp_inj vac_p 1k\nC_BN inn_inj vac_n 1k\nVACP vac_p 0 dc 0 ac 0.5\nVACN vac_n 0 dc 0 ac -0.5")

tia_cm1_sub = make_broken_subckt("tia_if",
    [("XMC1A c1oa s1cm c1t VDD", "XMC1A c1oa s1cm_inj c1t VDD")],
    "L_BRK s1cm s1cm_inj 1k\nC_BRK s1cm_inj vac_in 1k\nVAC vac_in 0 dc 0 ac 1")

tia_cm2_sub = make_broken_subckt("tia_if",
    [("XMC2A c2oa ocm c2t VDD", "XMC2A c2oa ocm_inj c2t VDD")],
    "L_BRK ocm ocm_inj 1k\nC_BRK ocm_inj vac_in 1k\nVAC vac_in 0 dc 0 ac 1")

gmu_stb_sub = make_broken_subckt("gm_unit_r5",
    [("XMP1 OUTN vcmfb VDD VDD", "XMP1 OUTN vcmfb_inj VDD VDD"),
     ("XMP2 OUTP vcmfb VDD VDD", "XMP2 OUTP vcmfb_inj VDD VDD")],
    "L_BRK vcmfb vcmfb_inj 1k\nC_BRK vcmfb_inj vac_in 1k\nVAC vac_in 0 dc 0 ac 1")

vga_stb_sub = make_broken_subckt("vga_chain_r5",
    [("XMDC1 a1p dcp dct VSS", "XMDC1 a1p dcp_inj dct VSS"),
     ("XMDC2 a1n dcn dct VSS", "XMDC2 a1n dcn_inj dct VSS")],
    "L_BP dcp dcp_inj 1k\nL_BN dcn dcn_inj 1k\nC_BP dcp_inj vac_p 1k\nC_BN dcn_inj vac_n 1k\nVACP vac_p 0 dc 0 ac 0.5\nVACN vac_n 0 dc 0 ac -0.5")

vcorep_stb_sub = make_broken_subckt("vco_replica",
    [("XMO1 oa vrep ot VDD", "XMO1 oa vrep_inj ot VDD")],
    "L_BRK vrep vrep_inj 1k\nC_BRK vrep_inj vac_in 1k\nVAC vac_in 0 dc 0 ac 1")

r2r_stb_sub = make_broken_subckt("r2r_buf",
    [("XMP2 OUT OUT pt VDD", "XMP2 OUT fb_inj pt VDD"),
     ("XMN2 OUT OUT nt VSS", "XMN2 OUT fb_inj nt VSS")],
    "L_BRK OUT fb_inj 1k\nC_BRK fb_inj vac_in 1k\nVAC vac_in 0 dc 0 ac 1")

vga_r5_sub = get_subckt("vga_r5")

for tag, mos, pas, temp, vdd in CORNERS:
    vtn_c = {"ss_85": 1.16, "ff_m40": 0.85, "fs_27": 0.96, "sf_27": 1.12}.get(tag, 1.05)

    # 1a. BGR
    txt = run_ng(f"stb_bgr_{tag}", stb_deck(f"bgr_{tag}", mos, pas, temp, vdd, f"""
{bgr_stb_sub}
VDD vdd 0 {vdd}
VSS vss 0 0
V1 i1 0 1.0
V2 i2 0 1.0
V3 i3 0 1.0
V4 i4 0 1.0
V5 i5 0 1.0
V6 i6 0 1.0
V7 i7 0 1.0
V8 i8 0 1.0
XDUT i1 i2 i3 i4 i5 i6 i7 i8 vcm vbg vdd vss bgr_bias_stb
""", "v(xdut.pb_bg)"))
    stb_results.setdefault("bgr_main", {})[tag] = analyze_loop(parse_ac_table(txt))

    # 1b. LNA replica
    txt = run_ng(f"stb_lna_{tag}", stb_deck(f"lna_{tag}", mos, pas, temp, vdd, f"""
{lna_stb_sub}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 47u
RRFIN rfin 0 10G
XDUT rfin iref op on vdd vss lna_nc_r5_stb
""", "v(xdut.vb2)"))
    stb_results.setdefault("lna_replica", {})[tag] = analyze_loop(parse_ac_table(txt))

    # 1c. RF_GM CMFB (gmfix)
    txt = run_ng(f"stb_rfgm_{tag}", stb_deck(f"rfgm_{tag}", mos, pas, temp, vdd, f"""
{rfgm_stb_sub}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 47u
VIP inp 0 2.0
VIN inn 0 2.0
RLP op 0 200
RLN on 0 200
XDUT inp inn iref op on vdd vss rf_gm_stb
""", "v(xdut.vcm_o)"))
    stb_results.setdefault("rfgm_cmfb", {})[tag] = analyze_loop(parse_ac_table(txt))

    # 1d. TIA DM loop (with realistic 500 ohm mixer source Z + 200fF load)
    txt = run_ng(f"stb_tiadm_{tag}", stb_deck(f"tiadm_{tag}", mos, pas, temp, vdd, f"""
{tia_dm_sub}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 47u
VVCM vcm 0 0.81
RINP inp vcm 500
RINN inn vcm 500
CL1 op 0 200f
CL2 on 0 200f
XDUT inp inn iref vcm op on vdd vss tia_if_stb
""", "v(inp)-v(inn)"))
    stb_results.setdefault("tia_dm", {})[tag] = analyze_loop(parse_ac_table(txt))

    # 1e. TIA CMFB1
    txt = run_ng(f"stb_tiacm1_{tag}", stb_deck(f"tiacm1_{tag}", mos, pas, temp, vdd, f"""
{tia_cm1_sub}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 47u
VVCM vcm 0 0.81
RINP inp vcm 500
RINN inn vcm 500
CL1 op 0 200f
CL2 on 0 200f
XDUT inp inn iref vcm op on vdd vss tia_if_stb
""", "v(xdut.s1cm)"))
    stb_results.setdefault("tia_cmfb1", {})[tag] = analyze_loop(parse_ac_table(txt))

    # 1f. TIA CMFB2
    txt = run_ng(f"stb_tiacm2_{tag}", stb_deck(f"tiacm2_{tag}", mos, pas, temp, vdd, f"""
{tia_cm2_sub}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 47u
VVCM vcm 0 0.81
RINP inp vcm 500
RINN inn vcm 500
CL1 op 0 200f
CL2 on 0 200f
XDUT inp inn iref vcm op on vdd vss tia_if_stb
""", "v(xdut.ocm)"))
    stb_results.setdefault("tia_cmfb2", {})[tag] = analyze_loop(parse_ac_table(txt))

    # 1g. gm_unit_r5 CMFB (2pF typical CBPF node cap)
    txt = run_ng(f"stb_gmu_{tag}", stb_deck(f"gmu_{tag}", mos, pas, temp, vdd, f"""
{gmu_stb_sub}
VDD vdd 0 {vdd}
VSS vss 0 0
VVCM vcm 0 {0.5495*vdd:.4f}
VVTN vtn 0 {vtn_c}
CL1 op 0 2p
CL2 on 0 2p
XDUT vcm vcm vtn vcm op on vdd vss gm_unit_r5_stb
""", "v(xdut.vcmfb)"))
    stb_results.setdefault("gm_unit_cmfb", {})[tag] = analyze_loop(parse_ac_table(txt))

    # 1h. vga_chain_r5 DOC loop at MIN & MAX gain
    for gname, gval in (("vga_doc_min", "vss"), ("vga_doc_max", "vdd")):
        txt = run_ng(f"stb_{gname}_{tag}", stb_deck(f"{gname}_{tag}", mos, pas, temp, vdd, f"""
{vga_r5_sub}
{vga_stb_sub}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 47u
VINP inp 0 1.8
VINN inn 0 1.8
CL1 op 0 300f
CL2 on 0 300f
XDUT inp inn {gval} {gval} {gval} {gval} {gval} {gval} iref op on vdd vss vga_chain_r5_stb
""", "v(xdut.dcp)-v(xdut.dcn)"))
        stb_results.setdefault(gname, {})[tag] = analyze_loop(parse_ac_table(txt))

    # 1i. vco_replica at VBP=0.7V and 1.5V
    for vbp_lbl, vbp_v in (("vcorep_0v7", 0.7), ("vcorep_1v5", 1.5)):
        txt = run_ng(f"stb_{vbp_lbl}_{tag}", stb_deck(f"{vbp_lbl}_{tag}", mos, pas, temp, vdd, f"""
{vcorep_stb_sub}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 47u
VVBP vbp 0 {vbp_v}
CMAIN vbn 0 1.5p
XDUT vbp iref vbn vdd vss vco_replica_stb
""", "v(xdut.vrep)"))
        stb_results.setdefault(vbp_lbl, {})[tag] = analyze_loop(parse_ac_table(txt))

    # 1j. r2r_buf driving 3.3pF (XCVD) and 10k+15pF (pad+probe)
    for rlbl, vin_v, load_s in (("r2r_xcvd_1v3", 1.3, "CL out 0 3.3p"), ("r2r_pad_0v8", 0.8, "RS out pad 10k\nCP pad 0 15p")):
        txt = run_ng(f"stb_{rlbl}_{tag}", stb_deck(f"{rlbl}_{tag}", mos, pas, temp, vdd, f"""
{r2r_stb_sub}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 47u
VIN in 0 {vin_v}
{load_s}
XDUT in iref out vdd vss r2r_buf_stb
""", "v(out)"))
        stb_results.setdefault(rlbl, {})[tag] = analyze_loop(parse_ac_table(txt))

print(f"\n{'Loop':14s} | {'TT 27C':23s} | {'TT -40C':23s} | {'SS 85C':23s} | {'FF -40C':23s} | {'FS 27C':23s} | {'SF 27C':23s}")
print("-"*165)
for lp, cmap in stb_results.items():
    row = f"{lp:14s}"
    for tag, *_ in CORNERS:
        r = cmap.get(tag)
        if not r: cell = "FAIL"
        else:
            pm_s = f"PM={r['pm_deg']:5.1f}" if r['pm_deg'] is not None else "PM=N/A"
            ug_s = f"{r['ugbw_MHz']:5.2f}M" if r['ugbw_MHz'] is not None else "  N/A "
            dc_s = f"{r['dc_dB']:3.0f}dB"
            cell = f"{pm_s} {dc_s} {ug_s}"
        row += f" | {cell:23s}"
    print(row)

# ----------------------------------------------------------------------
# 2. LNA RFIN AC-COUPLED vs DC-SHORTED (FIXED NF FORMULA!)
# ----------------------------------------------------------------------
print("\n==================== 2. LNA RFIN: AC-COUPLED vs DC-SHORTED ====================")
lna_sub = get_subckt("lna_nc_r5")
for mode, rfin_src in (("AC_COUPLED (100pF)", "VSIG src 0 dc 0 ac 1\nRSIG src n1 50\nCBLK n1 rfin 100p"),
                       ("DC_SHORT_GND (0ohm/inductor)", "VSIG src 0 dc 0 ac 1\nRSIG src rfin 50\nLSH rfin 0 3.5n")):
    for tag, mos, pas, temp, vdd in (("tt_27","typical","typical",27,3.3), ("ss_85","ss","ss",85,3.135), ("ff_m40","ff","ff",-40,3.465), ("fs_27","fs","typical",27,3.3), ("sf_27","sf","typical",27,3.3)):
        deck = f"""* LNA {mode} {tag}
{lib_hdr(mos, pas, temp)}
{lna_sub}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 47u
{rfin_src}
RLP op 0 100k
RLN on 0 100k
CL1 op 0 200f
CL2 on 0 200f
XDUT rfin iref op on vdd vss lna_nc_r5
.control
set num_threads=1
op
print v(rfin) i(vdd)
ac lin 3 1.57542g 1.57542g
let s21_db = db(v(op)-v(on)) - db(0.5)
let zin = v(rfin) / (-i(vsig))
let s11_db = db((zin - 50)/(zin + 50))
print s21_db[0] s11_db[0]
noise v(op,on) vsig lin 3 1.57542g 1.57542g
setplot noise1
let nf_db = 20*log10(inoise_spectrum[0] / sqrt(4*1.380649e-23*(273.15+{temp})*50))
print nf_db
quit
.endc
.end
"""
        out = run_ng(f"lna_{mode[:4]}_{tag}", deck)
        vals = {}
        for ln in out.splitlines():
            m = re.match(r"^\s*([a-z0-9_()\[\]]+)\s*=\s*([+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?)", ln, re.I)
            if m: vals[m.group(1).lower()] = float(m.group(2))
        print(f"  {mode:28s} {tag:6s}: V(RFIN)={vals.get('v(rfin)',0):.3f}V  Idd={-vals.get('i(vdd)',0)*1e3:5.2f}mA  Gain={vals.get('s21_db[0]',0):+5.1f}dB  S11={vals.get('s11_db[0]',0):+5.1f}dB  NF={vals.get('nf_db',0):4.2f}dB")

# ----------------------------------------------------------------------
# 3. VC_WIN_R5 WINDOW THRESHOLDS
# ----------------------------------------------------------------------
print("\n==================== 3. VC_WIN_R5 WINDOW THRESHOLDS ====================")
win_sub = get_subckt("vc_win_r5") + "\n" + get_subckt("inv_dig")
for tag, mos, pas, temp, vdd in CORNERS:
    deck = f"""* VC_WIN {tag}
{lib_hdr(mos, pas, temp)}
{win_sub}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 47u
VIN in 0 0
XWIN in iref hi lo vdd vss vc_win_r5
.control
set num_threads=1
dc vin 0 {vdd} 0.01
meas dc lo_trip when v(lo)={vdd/2} cross=1
meas dc hi_trip when v(hi)={vdd/2} cross=1
meas dc lo_0 find v(lo) at=0.1
meas dc hi_0 find v(hi) at=0.1
quit
.endc
.end
"""
    out = run_ng(f"win_{tag}", deck)
    vals = {m.group(1).lower(): float(m.group(2)) for m in re.finditer(r"^\s*(lo_trip|hi_trip|lo_0|hi_0)\s*=\s*([+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?)", out, re.M | re.I)}
    print(f"  {tag:6s} (VDD={vdd}V): HI_trip={vals.get('hi_trip',-1):.3f}V (HI@0.1V={vals.get('hi_0',-1):.1f}V),  LO_trip={vals.get('lo_trip',-1):.3f}V (LO@0.1V={vals.get('lo_0',-1):.1f}V)")

# ----------------------------------------------------------------------
# 4. BGR_BIAS PSRR & TEMPCO
# ----------------------------------------------------------------------
print("\n==================== 4. BGR_BIAS PSRR & TEMPCO ====================")
bgr_sub = get_subckt("bgr_bias")
for tag, mos, pas, temp, vdd in CORNERS:
    deck = f"""* BGR PSRR {tag}
{lib_hdr(mos, pas, temp)}
{bgr_sub}
VDD vdd 0 dc {vdd} ac 1
VSS vss 0 0
V1 i1 0 1.0
V2 i2 0 1.0
V3 i3 0 1.0
V4 i4 0 1.0
V5 i5 0 1.0
V6 i6 0 1.0
V7 i7 0 1.0
V8 i8 0 1.0
XBGR i1 i2 i3 i4 i5 i6 i7 i8 vcm vbg vdd vss bgr_bias
.control
set num_threads=1
ac dec 10 10 100meg
meas ac psrr_dc find vdb(vbg) at=10
meas ac psrr_100k find vdb(vbg) at=100k
meas ac psrr_16m find vdb(vbg) at=16.368meg
quit
.endc
.end
"""
    out = run_ng(f"bgr_psrr_{tag}", deck)
    vals = {m.group(1).lower(): float(m.group(2)) for m in re.finditer(r"^\s*(psrr_\w+)\s*=\s*([+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?)", out, re.M | re.I)}
    print(f"  {tag:6s}: PSRR(10Hz)={vals.get('psrr_dc',0):+6.1f} dB,  PSRR(100kHz)={vals.get('psrr_100k',0):+6.1f} dB,  PSRR(16.4MHz)={vals.get('psrr_16m',0):+6.1f} dB")

temps = [-40, -20, 0, 27, 50, 85, 105, 125]
vbgs = []
for T in temps:
    deck = f"""* BGR TC {T}
{lib_hdr('typical', 'typical', T)}
{bgr_sub}
VDD vdd 0 3.3
VSS vss 0 0
V1 i1 0 1.0
V2 i2 0 1.0
V3 i3 0 1.0
V4 i4 0 1.0
V5 i5 0 1.0
V6 i6 0 1.0
V7 i7 0 1.0
V8 i8 0 1.0
XBGR i1 i2 i3 i4 i5 i6 i7 i8 vcm vbg vdd vss bgr_bias
.control
set num_threads=1
op
print v(vbg)
quit
.endc
.end
"""
    out = run_ng(f"bgr_tc_{T}", deck)
    m = re.search(r"v\(vbg\)\s*=\s*([+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?)", out, re.I)
    vbgs.append(float(m.group(1)))
tc_ppm = (max(vbgs) - min(vbgs)) / (vbgs[3] * (125 - (-40))) * 1e6
print("  BGR TT Temp curve (-40..125C):", ", ".join(f"{T}C:{v:.4f}V" for T, v in zip(temps, vbgs)))
print(f"  BGR Box Tempco (-40..125C): {tc_ppm:.1f} ppm/C (ΔVbg = {(max(vbgs)-min(vbgs))*1e3:.2f} mV)")

(OUT_DIR / "part2a_stb.json").write_text(json.dumps(stb_results, indent=2))
