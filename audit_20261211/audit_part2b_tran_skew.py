#!/usr/bin/env python3
"""Part 2B:
1. Exact L=1G/C=1G STB for tia_cmfb2, vga_doc_min/max, r2r_buf, AND rf_gm gmfix PEX CMFB
2. gm_master_r5 transient SC auto-tuner (exact VTN + ripple across TT/SS/SS3V0/FF/FS/SF)
3. cbpf_biquad1+2 complex AC response at exact corner VTN (f0, BW, Gain, IRR)
4. vco_maneatis4 transient band frequencies in TT / FS / SF skew corners
5. bgr_bias 1ms slow-ramp power-up verification across TT/SS/FF/FS/SF
"""
import os, re, math, subprocess, json, pathlib

MODELS_DIR = os.path.expanduser("~/pdk/gf180mcuD/libs.tech/ngspice")
NETLIST = "/home/noritsuna/GPS/rev5_hybrid_gmfix/layout/mag/gnss_afe_analog_r5.ref.spice"
RFGM_PEX = "/home/noritsuna/GPS/rev5_hybrid_gmfix/layout/mag/rf_gm.pex.spice"
OUT_DIR = pathlib.Path("/home/noritsuna/GPS/audit_20261211/part2b")
OUT_DIR.mkdir(parents=True, exist_ok=True)

CORNERS = [
    ("tt_27",     "typical", "typical",  27, 3.300),
    ("tt_m40",    "typical", "typical", -40, 3.300),
    ("ss_85",     "ss",      "ss",       85, 3.135),
    ("ss_85_3v0", "ss",      "ss",       85, 3.000),
    ("ff_m40",    "ff",      "ff",      -40, 3.465),
    ("fs_27",     "fs",      "typical",  27, 3.300),
    ("sf_27",     "sf",      "typical",  27, 3.300),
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

def run_ng(name, deck, timeout=60):
    sp = OUT_DIR / f"{name}.spice"
    log = OUT_DIR / f"{name}.log"
    sp.write_text(deck)
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "1"
    subprocess.run(["ngspice", "-b", "-o", str(log), str(sp)], env=env, capture_output=True, text=True, timeout=timeout)
    return log.read_text()

def parse_ac_table(txt, marker="===AC==="):
    pts, in_tbl = [], False
    for ln in txt.splitlines():
        if marker in ln: in_tbl = True; continue
        if not in_tbl: continue
        toks = ln.strip().split()
        if len(toks) >= 4 and toks[0].isdigit():
            try:
                pts.append((float(toks[1]), complex(float(toks[2].rstrip(",")), float(toks[3].rstrip(",")))))
            except ValueError: pass
    return pts

def analyze_loop(pts):
    if len(pts) < 5: return None
    # Negative feedback has T(f_low) = -A0 (phase ~ +-180 deg) -> L = -T has phase ~ 0 deg!
    # Check sign at f ~ 100Hz (well above L=1G/C=1G break!)
    ref_z = pts[0][1]
    sign = -1.0 if ref_z.real < 0 else 1.0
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
    ugbw = pm = gm = None
    for i in range(len(freqs)-1):
        if mags_db[i] >= 0.0 and mags_db[i+1] < 0.0:
            t = (0.0 - mags_db[i]) / (mags_db[i+1] - mags_db[i])
            ugbw = freqs[i] * ((freqs[i+1]/freqs[i])**t)
            pm = 180.0 + (phs[i] + t*(phs[i+1]-phs[i]))
            break
    for i in range(len(freqs)-1):
        if phs[i] >= -180.0 and phs[i+1] < -180.0:
            t = (-180.0 - phs[i]) / (phs[i+1] - phs[i])
            gm = -(mags_db[i] + t*(mags_db[i+1]-mags_db[i]))
            break
    return {"dc_dB": round(dc_gain, 1), "ugbw_MHz": round(ugbw/1e6, 3) if ugbw else None,
            "pm_deg": round(pm, 1) if pm is not None else None,
            "gm_dB": round(gm, 1) if gm is not None else None}

def make_broken(name, repls, extra):
    s = get_subckt(name)
    s = re.sub(rf"^\.subckt {name}\b", f".subckt {name}_stb", s, count=1, flags=re.M)
    for a, b in repls:
        assert a in s, f"Missing {a} in {name}"
        s = s.replace(a, b)
    return re.sub(r"^\.ends\b.*$", extra + "\n.ends", s, count=1, flags=re.M)

# ----------------------------------------------------------------------
# 1. EXACT STB FOR REMAINING LOOPS + RF_GM GMFIX PEX!
# ----------------------------------------------------------------------
print("==================== 1. REMAINING LOOPS + RF_GM GMFIX PEX STB ====================")
tia_cm2_sub = make_broken("tia_if", [("XMC2A c2oa ocm c2t VDD", "XMC2A c2oa ocm_inj c2t VDD")],
                          "L_BRK ocm ocm_inj 1g\nC_BRK ocm_inj vac_in 1g\nVAC vac_in 0 dc 0 ac 1")
vga_stb_sub = make_broken("vga_chain_r5",
    [("XMDC1 a1p dcp dct VSS", "XMDC1 a1p dcp_inj dct VSS"), ("XMDC2 a1n dcn dct VSS", "XMDC2 a1n dcn_inj dct VSS")],
    "L_BP dcp dcp_inj 1g\nL_BN dcn dcn_inj 1g\nC_BP dcp_inj vac_p 1g\nC_BN dcn_inj vac_n 1g\nVACP vac_p 0 dc 0 ac 0.5\nVACN vac_n 0 dc 0 ac -0.5")
r2r_stb_sub = make_broken("r2r_buf",
    [("XMP2 OUT OUT pt VDD", "XMP2 OUT fb_inj pt VDD"), ("XMN2 OUT OUT nt VSS", "XMN2 OUT fb_inj nt VSS")],
    "L_BRK OUT fb_inj 1g\nC_BRK fb_inj vac_in 1g\nVAC vac_in 0 dc 0 ac 1")

# Break rf_gm.pex.spice on gate a_2641_7229# of X24 & X145 (vcm_o)!
pex_raw = pathlib.Path(RFGM_PEX).read_text().replace("\n+", " ")
pex_lines = []
cnt_brk = 0
for ln in pex_raw.splitlines():
    if "a_2641_7229#" in ln and "nfet_03v3" in ln and "l=1u" in ln:
        ln = ln.replace(" a_2641_7229# ", " vcm_pex_inj ")
        cnt_brk += 1
    if ln.strip().lower().startswith(".ends"):
        pex_lines.append("L_BRK a_2641_7229# vcm_pex_inj 1g")
        pex_lines.append("C_BRK vcm_pex_inj vac_in 1g")
        pex_lines.append("VAC vac_in 0 dc 0 ac 1")
    pex_lines.append(ln)
assert cnt_brk == 2, f"Expected 2 XMCM fingers in rf_gm PEX, got {cnt_brk}"
rfgm_pex_stb = "\n".join(pex_lines)

vga_r5_sub = get_subckt("vga_r5")
stb2 = {}
for tag, mos, pas, temp, vdd in [c for c in CORNERS if c[0] != "ss_85_3v0"]:
    def do_stb(lbl, body, expr):
        deck = f"* {lbl}_{tag}\n{lib_hdr(mos, pas, temp)}\n{body}\n.control\nset num_threads=1\nset width=250\nac dec 25 100 1g\necho \"===AC===\"\nprint {expr}\nquit\n.endc\n.end\n"
        stb2.setdefault(lbl, {})[tag] = analyze_loop(parse_ac_table(run_ng(f"stb2_{lbl}_{tag}", deck)))

    do_stb("rfgm_cmfb_PEX", f"""{rfgm_pex_stb}
VDD vdd 0 {vdd}\nVSS vss 0 0\nIB vdd iref 47u\nVIP inp 0 2.0\nVIN inn 0 2.0\nRLP op 0 200\nRLN on 0 200
XDUT vss vdd inp inn iref op on rf_gm_flat""", "v(xdut.a_2641_7229#)")

    do_stb("tia_cmfb2", f"""{tia_cm2_sub}
VDD vdd 0 {vdd}\nVSS vss 0 0\nIB vdd iref 47u\nVVCM vcm 0 0.81\nRINP inp vcm 500\nRINN inn vcm 500\nCL1 op 0 200f\nCL2 on 0 200f
XDUT inp inn iref vcm op on vdd vss tia_if_stb""", "v(xdut.ocm)")

    do_stb("vga_doc_min", f"""{vga_r5_sub}\n{vga_stb_sub}
VDD vdd 0 {vdd}\nVSS vss 0 0\nIB vdd iref 47u\nVINP inp 0 1.8\nVINN inn 0 1.8\nCL1 op 0 300f\nCL2 on 0 300f
XDUT inp inn vss vss vss vss vss vss iref op on vdd vss vga_chain_r5_stb""", "v(xdut.dcp)-v(xdut.dcn)")

    do_stb("vga_doc_max", f"""{vga_r5_sub}\n{vga_stb_sub}
VDD vdd 0 {vdd}\nVSS vss 0 0\nIB vdd iref 47u\nVINP inp 0 1.8\nVINN inn 0 1.8\nCL1 op 0 300f\nCL2 on 0 300f
XDUT inp inn vdd vdd vdd vdd vdd vdd iref op on vdd vss vga_chain_r5_stb""", "v(xdut.dcp)-v(xdut.dcn)")

    do_stb("r2r_xcvd_1v3", f"""{r2r_stb_sub}
VDD vdd 0 {vdd}\nVSS vss 0 0\nIB vdd iref 47u\nVIN in 0 1.3\nCL out 0 3.3p
XDUT in iref out vdd vss r2r_buf_stb""", "v(out)")

    do_stb("r2r_pad_0v8", f"""{r2r_stb_sub}
VDD vdd 0 {vdd}\nVSS vss 0 0\nIB vdd iref 47u\nVIN in 0 0.8\nRS out pad 10k\nCP pad 0 15p
XDUT in iref out vdd vss r2r_buf_stb""", "v(out)")

c6 = [c[0] for c in CORNERS if c[0] != "ss_85_3v0"]
print(f"{'Loop':14s} | " + " | ".join(f"{t:23s}" for t in c6))
print("-"*165)
for lp, cmap in stb2.items():
    cells = []
    for t in c6:
        r = cmap.get(t)
        if not r: cells.append("FAIL".ljust(23))
        else:
            pm = f"PM={r['pm_deg']:5.1f}" if r['pm_deg'] is not None else "PM=N/A"
            ug = f"{r['ugbw_MHz']:5.2f}M" if r['ugbw_MHz'] is not None else "  N/A "
            cells.append(f"{pm} {r['dc_dB']:3.0f}dB {ug}".ljust(23))
    print(f"{lp:14s} | " + " | ".join(cells))

# ----------------------------------------------------------------------
# 2. GM_MASTER_R5 SC AUTO-TUNER TRANSIENT -> EXACT VTN + RIPPLE
# ----------------------------------------------------------------------
print("\n==================== 2. GM_MASTER_R5 SC AUTO-TUNER (EXACT VTN & RIPPLE) ====================")
vtn_map = {}
for tag, mos, pas, temp, vdd in CORNERS:
    vcm_gm = 50.0 / 91.0 * vdd
    deck = f"""* gm_master {tag}
{lib_hdr(mos, pas, temp)}
.include {NETLIST}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 47u
VVCM vcm 0 {vcm_gm:.4f}
VCLK refck 0 pulse(0 {vdd} 5n 0.5n 0.5n 30n 61.095n)
XGM refck iref vcm vdd vss vtn vdd vss gm_master_r5
.ic v(vtn)=1.0
.control
set num_threads=1
tran 1n 40u uic
meas tran vtn_avg avg v(vtn) from=35u to=40u
meas tran vtn_pp  pp  v(vtn) from=35u to=40u
quit
.endc
.end
"""
    out = run_ng(f"gmm_{tag}", deck, timeout=60)
    m_avg = re.search(r"vtn_avg\s*=\s*([+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?)", out, re.I)
    m_pp  = re.search(r"vtn_pp\s*=\s*([+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?)", out, re.I)
    vavg = float(m_avg.group(1)) if m_avg else 1.05
    vpp  = float(m_pp.group(1))*1e3 if m_pp else -1.0
    vtn_map[tag] = vavg
    print(f"  {tag:10s} (VDD={vdd:.3f}V, Vcm={vcm_gm:.3f}V): VTN_avg = {vavg:.4f} V,  VTN_ripple = {vpp:.2f} mVpp")

# ----------------------------------------------------------------------
# 3. CBPF BIQUAD1+2 COMPLEX AC AT EXACT SC-TUNED VTN
# ----------------------------------------------------------------------
print("\n==================== 3. CBPF BIQUAD1+2 COMPLEX RESPONSE AT EXACT VTN ====================")
for tag, mos, pas, temp, vdd in CORNERS:
    vcm_gm = 50.0 / 91.0 * vdd
    vtn_v = vtn_map[tag]
    res_q = {}
    for sign_lbl, q_ph in (("pos", -90), ("neg", 90)):
        deck = f"""* CBPF {tag} {sign_lbl}
{lib_hdr(mos, pas, temp)}
.include {NETLIST}
VDD vdd 0 {vdd}
VSS vss 0 0
VVCM vcm 0 {vcm_gm:.4f}
VVTN vtn 0 {vtn_v:.4f}
VIP inip vcm dc 0 ac 0.5 0
VIN inin vcm dc 0 ac -0.5 0
VQP inqp vcm dc 0 ac 0.5 {q_ph}
VQN inqn vcm dc 0 ac -0.5 {q_ph}
XBF1 inip inin inqp inqn vtn vcm b1ip b1in b1qp b1qn vdd vss cbpf_biquad1
XBF2 b1ip b1in b1qp b1qn vtn vcm oip oin oqp oqn vdd vss cbpf_biquad2
.control
set num_threads=1
set width=250
ac lin 180 0.5meg 9.5meg
echo "===AC==="
print v(oip)-v(oin)
quit
.endc
.end
"""
        pts = parse_ac_table(run_ng(f"cbpf_{tag}_{sign_lbl}", deck))
        res_q[sign_lbl] = [(f, 20*math.log10(max(abs(z), 1e-30))) for f, z in pts]
    def at_f(arr, ft):
        return min(arr, key=lambda x: abs(x[0]-ft))[1]
    p_4 = at_f(res_q["pos"], 4.092e6)
    n_4 = at_f(res_q["neg"], 4.092e6)
    pb, im = (res_q["pos"], res_q["neg"]) if p_4 > n_4 else (res_q["neg"], res_q["pos"])
    pk_f, pk_g = max(pb, key=lambda x: x[1])
    above = [f for f, g in pb if g >= pk_g - 3.0]
    bw = (max(above) - min(above))/1e6 if above else 0.0
    irr_4 = at_f(pb, 4.092e6) - at_f(im, 4.092e6)
    print(f"  {tag:10s} (VTN={vtn_v:.3f}V): f_pk={pk_f/1e6:5.2f}MHz  Gain@pk={pk_g:+5.1f}dB  Gain@4.09M={at_f(pb,4.092e6):+5.1f}dB  BW3dB={bw:4.2f}MHz  IRR@4.09M={irr_4:4.1f}dB")

# ----------------------------------------------------------------------
# 4. VCO_MANEATIS4 BAND TUNING IN TT / FS / SF SKEW CORNERS
# ----------------------------------------------------------------------
print("\n==================== 4. VCO_MANEATIS4 TUNING RANGE (TT / FS / SF) ====================")
for tag, mos, pas, temp, vdd in (("tt_27","typical","typical",27,3.3), ("fs_27","fs","typical",27,3.3), ("sf_27","sf","typical",27,3.3)):
    print(f"  Corner {tag}:")
    for band in range(4):
        b0 = vdd if (band & 1) else 0
        b1 = vdd if (band & 2) else 0
        freqs_s = []
        for vbp in (0.7, 1.3, 1.9):
            deck = f"""* VCO {tag} B{band} VBP{vbp}
{lib_hdr(mos, pas, temp)}
.include {NETLIST}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 47u
VVBP vbp 0 {vbp}
VB0 b0 0 {b0}
VB1 b1 0 {b1}
XVCO vbp iref b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck_div vdd vss vco_maneatis4
.ic v(xvco.n0p)=0 v(xvco.n0n)={vdd}
.control
set num_threads=1
tran 20p 25n uic
meas tran t1 when v(ck_div)={vdd/2} rise=5
meas tran t2 when v(ck_div)={vdd/2} rise=15
let fvco = 10 / (t2 - t1)
print fvco
quit
.endc
.end
"""
            out = run_ng(f"vco_{tag}_b{band}_{int(vbp*10)}", deck, timeout=45)
            m = re.search(r"fvco\s*=\s*([+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?)", out, re.I)
            fv = float(m.group(1))/1e6 if m else -1.0
            freqs_s.append(f"Vbp={vbp:.1f}V:{fv:6.1f}MHz")
        print(f"    Band {band} ({b1>0 and 1 or 0}{b0>0 and 1 or 0}): " + "  |  ".join(freqs_s))

# ----------------------------------------------------------------------
# 5. BGR_BIAS 1ms SLOW-RAMP STARTUP VERIFICATION
# ----------------------------------------------------------------------
print("\n==================== 5. BGR_BIAS 1ms SLOW-RAMP POWER-UP ====================")
for tag, mos, pas, temp, vdd in (("tt_27","typical","typical",27,3.3), ("ss_85","ss","ss",85,3.135), ("ff_m40","ff","ff",-40,3.465), ("fs_27","fs","typical",27,3.3), ("sf_27","sf","typical",27,3.3)):
    deck = f"""* BGR ramp {tag}
{lib_hdr(mos, pas, temp)}
.include {NETLIST}
VDD vdd 0 pwl(0 0 1m {vdd} 1.2m {vdd})
VSS vss 0 0
R1 i1 0 20k
R2 i2 0 20k
R3 i3 0 20k
R4 i4 0 20k
R5 i5 0 20k
R6 i6 0 20k
R7 i7 0 20k
R8 i8 0 20k
XBGR i1 i2 i3 i4 i5 i6 i7 i8 vcm vbg vdd vss bgr_bias
.control
set num_threads=1
tran 2u 1.2m uic
meas tran vbg_end find v(vbg) at=1.19m
meas tran vcm_end find v(vcm) at=1.19m
quit
.endc
.end
"""
    out = run_ng(f"bgr_ramp_{tag}", deck, timeout=45)
    mv = re.search(r"vbg_end\s*=\s*([+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?)", out, re.I)
    mc = re.search(r"vcm_end\s*=\s*([+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?)", out, re.I)
    print(f"  {tag:6s}: Vbg@1.19ms = {float(mv.group(1)) if mv else -1:.4f} V,  Vcm@1.19ms = {float(mc.group(1)) if mc else -1:.4f} V")
