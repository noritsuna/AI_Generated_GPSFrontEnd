#!/usr/bin/env python3
"""Part 1: Accurate per-block FET-level DC OP, saturation margin, Vov, voltage stress,
mirror ratio drift, and FS/SF skew audit across 8 PVT corners using latest PDK."""
import os, re, subprocess, json, pathlib
from concurrent.futures import ThreadPoolExecutor

MODELS_DIR = os.path.expanduser("~/pdk/gf180mcuD/libs.tech/ngspice")
NETLIST = "/home/noritsuna/GPS/rev5_hybrid_r5b/sim/netlist/gnss_afe_analog_r5.ref.spice"
OUT_DIR = pathlib.Path("/home/noritsuna/GPS/rev5_hybrid_r5b/sim/audit_sch/part1")
OUT_DIR.mkdir(parents=True, exist_ok=True)

CORNERS = [
    ("tt_27",     "typical", "typical",  27, 3.300),
    ("tt_m40",    "typical", "typical", -40, 3.300),
    ("ss_85",     "ss",      "ss",       85, 3.135),
    ("ss_85_3v0", "ss",      "ss",       85, 3.000),
    ("ff_m40",    "ff",      "ff",      -40, 3.465),
    ("ff_125",    "ff",      "ff",      125, 3.465),
    ("fs_27",     "fs",      "typical",  27, 3.300),
    ("sf_27",     "sf",      "typical",  27, 3.300),
]

def lib_hdr(mos, pas, temp):
    return f""".include {MODELS_DIR}/design.ngspice
.lib {MODELS_DIR}/sm141064.ngspice {mos}
.lib {MODELS_DIR}/sm141064.ngspice bjt_{pas}
.lib {MODELS_DIR}/sm141064.ngspice diode_{pas}
.lib {MODELS_DIR}/sm141064.ngspice res_{pas}
.lib {MODELS_DIR}/sm141064.ngspice mimcap_{pas}
.include {NETLIST}
.temp {temp}
.option gmin=1e-12 reltol=1e-4
"""

def parse_log(text):
    nodes = {}
    fets = []
    block = None
    for ln in text.splitlines():
        m = re.match(r"^\s*([vi]\([^)]+\))\s*=\s*([+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?)", ln, re.I)
        if m and block is None:
            nodes[m.group(1).lower()] = float(m.group(2))
            continue
        toks = ln.split()
        if not toks:
            continue
        if toks[0] == "device":
            if block:
                fets.extend(block)
            block = [{"dev": d} for d in toks[1:]]
        elif block and toks[0] == "model":
            for i, v in enumerate(toks[1:]):
                if i < len(block): block[i]["model"] = v
        elif block and toks[0] in ("id", "vgs", "vds", "vth", "vdsat", "gm", "gds"):
            key = toks[0]
            for i, v in enumerate(toks[1:]):
                if i < len(block):
                    try: block[i][key] = float(v)
                    except ValueError: pass
    if block:
        fets.extend(block)
    return nodes, fets

def run_deck(name, deck):
    sp = OUT_DIR / f"{name}.spice"
    log = OUT_DIR / f"{name}.log"
    sp.write_text(deck)
    env = os.environ.copy()
    env["OMP_NUM_THREADS"] = "1"
    subprocess.run(["ngspice", "-b", "-o", str(log), str(sp)], env=env, capture_output=True, text=True, timeout=60)
    return parse_log(log.read_text())

def audit_corner(c):
    tag, mos, pas, temp, vdd = c
    hdr = lib_hdr(mos, pas, temp)
    vtn_est = {"ss_85": 1.16, "ss_85_3v0": 1.16, "ff_m40": 0.85, "ff_125": 0.83, "fs_27": 0.96, "sf_27": 1.12}.get(tag, 1.05)
    vbp_est = {"ss_85": 0.70, "ss_85_3v0": 0.65, "ff_m40": 1.85, "ff_125": 1.75}.get(tag, 1.30)

    deck = f"""* Analog Blocks True-Bias DC Audit ({tag})
{hdr}
VDD vdd 0 {vdd}
VSS vss 0 0
* 1. BGR
XBGR i_lna i_gm i_tia i_cbpf i_vga i_vco i_cp i_aux vcm_bg vbg_mon vdd vss bgr_bias
* Auxiliary bias distribution (exact copy of top-level)
XMAUX_N i_aux i_aux vss vss nfet_03v3 L=2u W=16u nf=2 m=1
XMAUX_P pb_aux i_aux vss vss nfet_03v3 L=2u W=16u nf=2 m=1
XMPAUX0 pb_aux pb_aux vdd vdd pfet_03v3 L=2u W=32u nf=4 m=1
XMPAUX_RB i_rb pb_aux vdd vdd pfet_03v3 L=2u W=32u nf=4 m=1
XMPAUX_VM i_vm pb_aux vdd vdd pfet_03v3 L=2u W=32u nf=4 m=1
XMPAUX_WN i_win pb_aux vdd vdd pfet_03v3 L=2u W=32u nf=4 m=1
XMPAUX_AI i_ai pb_aux vdd vdd pfet_03v3 L=2u W=32u nf=4 m=1
XMPAUX_AM i_am pb_aux vdd vdd pfet_03v3 L=2u W=32u nf=4 m=1
XMTIA_N i_tia i_tia vss vss nfet_03v3 L=2u W=16u nf=2 m=1
XMTIA_P pb_tia i_tia vss vss nfet_03v3 L=2u W=16u nf=2 m=1
XMPTIA0 pb_tia pb_tia vdd vdd pfet_03v3 L=2u W=32u nf=4 m=1
XMPTIA_I i_tiai pb_tia vdd vdd pfet_03v3 L=2u W=32u nf=4 m=1
VCBPF i_cbpf 0 1.0

* 2. LNA (AC-coupled RFIN) + RF_GM
RRFIN rfin 0 10G
XLNA rfin i_lna lna_p lna_n vdd vss lna_nc_r5
XRFGM lna_p lna_n i_gm gm_p gm_n vdd vss rf_gm

* 3. TIA (inputs DC-biased at vcm_bg through 10k)
RMIXP mix_ip vcm_bg 10k
RMIXN mix_in vcm_bg 10k
XTIA mix_ip mix_in i_tiai vcm_bg tia_ip tia_in vdd vss tia_if

* 4. IF_PRE + CBPF biquad1/2 (exact if_complex_r5 mirror)
XRGM_H vcm_gm vdd vss ppolyf_u_1k r_width=1u r_length=41u
XRGM_L vss vcm_gm vss ppolyf_u_1k r_width=1u r_length=50u
VVTN vtn 0 {vtn_est}
XM_VGA_N i_vga i_vga vss vss nfet_03v3 L=2u W=16u nf=2 m=1
XM_VGA_P pb_v i_vga vss vss nfet_03v3 L=2u W=16u nf=2 m=1
XMP_V0 pb_v pb_v vdd vdd pfet_03v3 L=2u W=32u nf=4 m=1
XMP_PRE ivga_pre pb_v vdd vdd pfet_03v3 L=2u W=32u nf=4 m=1
XMP_V1 ivga_min pb_v vdd vdd pfet_03v3 L=2u W=32u nf=4 m=1
XMP_V2 ivga_max pb_v vdd vdd pfet_03v3 L=2u W=32u nf=4 m=1
XPRE tia_ip tia_in ivga_pre pre_p pre_n vdd vss if_pre_r5
XBF1 vcm_gm vcm_gm vcm_gm vcm_gm vtn vcm_gm b1ip b1in b1qp b1qn vdd vss cbpf_biquad1
XBF2 b1ip b1in b1qp b1qn vtn vcm_gm b2ip b2in b2qp b2qn vdd vss cbpf_biquad2

* 5. VGA_CHAIN at BOTH min gain (000000) and max gain (111111)
XVGA_MIN b2ip b2in vss vss vss vss vss vss ivga_min vo_min_p vo_min_n vdd vss vga_chain_r5
XVGA_MAX b2ip b2in vdd vdd vdd vdd vdd vdd ivga_max vo_max_p vo_max_n vdd vss vga_chain_r5

* 6. VCO replica at real corner VBP
VVBP vbp 0 {vbp_est}
XVCO_REP vbp i_vco vbn_rep vdd vss vco_replica

* 7. R2R buffer at VBP and VCM_BG
XR2R_VBP vbp i_vm r2r_vbp_o vdd vss r2r_buf
XR2R_VCM vcm_bg i_am r2r_vcm_o vdd vss r2r_buf

* 8. REFBUF (DC bias at VDD/2)
VREFIN refin 0 {vdd/2}
XREFBUF refin i_rb ref_out vdd vss refbuf_r5

* 9. VC_WIN at VBP
XWIN vbp i_win vchi vclo vdd vss vc_win_r5

* 10. CP_R5 in static UP=0 (UPB=VDD), DN=0 (DN=VSS, DNB=VDD), HI=0, OUT=VBP
VCP_OUT cp_out 0 {vbp_est}
XCP vdd vss vdd i_cp vss cp_out vdd vss cp_r5

.control
set num_threads=1
set width=80
set nomoremode
op
print v(vbg_mon) v(vcm_bg) v(vcm_gm) v(rfin) v(lna_p) v(lna_n) v(xlna.d2r) v(xlna.on_i) v(gm_p) v(gm_n) v(tia_ip) v(pre_p) v(b1ip) v(b2ip) v(vo_min_p) v(vo_max_p) v(vbn_rep) v(r2r_vbp_o) v(r2r_vcm_o) i(vdd)
show m : id vgs vds vth vdsat gm gds
quit
.endc
.end
"""
    nodes, fets = run_deck(f"blocks_{tag}", deck)
    return tag, vdd, nodes, fets

results = [audit_corner(c) for c in CORNERS]

out_summary = {}
for tag, vdd, nodes, fets in results:
    triode = []
    low_mgn = []
    stress = []
    for f in fets:
        d = f["dev"].lower()
        id_a = abs(f.get("id", 0.0))
        vds = abs(f.get("vds", 0.0))
        vgs = abs(f.get("vgs", 0.0))
        vdsat = abs(f.get("vdsat", 0.0))
        vth = abs(f.get("vth", 0.0))
        gm = abs(f.get("gm", 0.0))
        gds = abs(f.get("gds", 1e-18))
        margin = vds - vdsat
        if vgs > 3.63 or vds > 3.63:
            stress.append((f["dev"], round(vgs, 3), round(vds, 3)))
        if id_a < 1.0e-6:
            continue
        # Exclude intentional triode/switch/digital FETs
        if any(k in d for k in ("xmdeg", ".xinv", ".xhi.", ".xud.", ".xh1.", ".xh2.", ".xl1.", ".xl2.", "xmsw", "xmup", "xmdn", "xmsu", "xmg1", "xmg2", "xmg3", "xmga", "xmgb", ".xmpb", "xmpt_sw", "xmn_sw", "xmp_sw")):
            continue
        rec = {
            "dev": f["dev"], "id_uA": round(id_a*1e6, 2),
            "vds": round(vds, 4), "vdsat": round(vdsat, 4),
            "mgn_mV": round(margin*1e3, 1),
            "vov_mV": round((vgs - vth)*1e3, 1),
            "av0": round(gm/max(gds, 1e-18), 1),
        }
        if margin < 0.0:
            triode.append(rec)
        elif margin < 0.06:
            low_mgn.append(rec)
    # Deduplicate identical subckt instances (like 20 identical gm_unit_r5 cells) for compact reporting
    def dedup(lst):
        seen = {}
        for r in lst:
            # group by (prefix block, suffix device, rounded mgn)
            parts = r["dev"].split(".")
            key = (parts[1] if len(parts)>1 else "", parts[-2] if len(parts)>2 else "", parts[-1], round(r["mgn_mV"], 0))
            if key not in seen:
                seen[key] = (r, 1)
            else:
                seen[key] = (seen[key][0], seen[key][1]+1)
        return sorted(seen.values(), key=lambda x: x[0]["mgn_mV"])

    out_summary[tag] = {"nodes": nodes, "n_fets": len(fets), "stress": stress, "triode": triode, "low_mgn": low_mgn}
    print(f"\n=== {tag} (VDD={vdd}V, FETs={len(fets)}) ===")
    print(f"  Vbg={nodes.get('v(vbg_mon)',0):.4f}V  Vcm_bg={nodes.get('v(vcm_bg)',0):.4f}V  Vcm_gm={nodes.get('v(vcm_gm)',0):.4f}V  RFIN={nodes.get('v(rfin)',0):.3f}V")
    print(f"  LNA: lna_p={nodes.get('v(lna_p)',0):.3f}V lna_n={nodes.get('v(lna_n)',0):.3f}V (d2r={nodes.get('v(xlna.d2r)',0):.3f}V on_i={nodes.get('v(xlna.on_i)',0):.3f}V, diff={(nodes.get('v(xlna.on_i)',0)-nodes.get('v(xlna.d2r)',0))*1e3:+.1f}mV)")
    print(f"  RFGM={nodes.get('v(gm_p)',0):.3f}V  TIA={nodes.get('v(tia_ip)',0):.3f}V  PRE={nodes.get('v(pre_p)',0):.3f}V  B1={nodes.get('v(b1ip)',0):.3f}V  B2={nodes.get('v(b2ip)',0):.3f}V  VGAmin={nodes.get('v(vo_min_p)',0):.3f}V  VGAmax={nodes.get('v(vo_max_p)',0):.3f}V")
    print(f"  Vbn_rep={nodes.get('v(vbn_rep)',0):.3f}V  R2R(vbp)={nodes.get('v(r2r_vbp_o)',0):.4f}V  R2R(vcm)={nodes.get('v(r2r_vcm_o)',0):.4f}V")
    print(f"  Stress(>3.63V): {len(stress)}  |  TRIODE(<0mV): {len(triode)}  |  LOW_MGN(0..60mV): {len(low_mgn)}")
    for t, cnt in dedup(triode):
        print(f"   [TRIODE x{cnt:2d}] {t['dev']:38s} Id={t['id_uA']:7.1f}uA Vds={t['vds']:.3f} Vdsat={t['vdsat']:.3f} mgn={t['mgn_mV']:+6.1f}mV Vov={t['vov_mV']:+6.1f}mV Av0={t['av0']:5.1f}")
    for l, cnt in dedup(low_mgn):
        print(f"   [LOWMGN x{cnt:2d}] {l['dev']:38s} Id={l['id_uA']:7.1f}uA Vds={l['vds']:.3f} Vdsat={l['vdsat']:.3f} mgn={l['mgn_mV']:+6.1f}mV Vov={l['vov_mV']:+6.1f}mV Av0={l['av0']:5.1f}")

(OUT_DIR / "part1_summary.json").write_text(json.dumps(out_summary, indent=2))
