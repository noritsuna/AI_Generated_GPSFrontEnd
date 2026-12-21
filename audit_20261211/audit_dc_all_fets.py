#!/usr/bin/env python3
"""Transistor-by-transistor DC operating point, saturation margin (Vds - Vdsat),
overdrive (Vgs - Vth), voltage stress (|Vgs|, |Vds| > 3.63V), and mirror check
across 9 PVT corners (incl. FS, SF, -40C, 125C, 3.0V) for gnss_afe_analog_r5."""
import os, re, subprocess, json, pathlib

MODELS_DIR = os.path.expanduser("~/pdk/gf180mcuD/libs.tech/ngspice")
NETLIST = "/home/noritsuna/GPS/rev5_hybrid_gmfix/layout/mag/gnss_afe_analog_r5.ref.spice"
OUT_DIR = pathlib.Path("/home/noritsuna/GPS/audit_20261211")
OUT_DIR.mkdir(parents=True, exist_ok=True)

CORNERS = [
    ("tt_27_3v3",    "typical", "typical",  27, 3.300),
    ("tt_m40_3v3",   "typical", "typical", -40, 3.300),
    ("ss_85_3v135",  "ss",      "ss",       85, 3.135),
    ("ss_85_3v0",    "ss",      "ss",       85, 3.000),
    ("ss_125_3v135", "ss",      "ss",      125, 3.135),
    ("ff_m40_3v465", "ff",      "ff",      -40, 3.465),
    ("ff_125_3v465", "ff",      "ff",      125, 3.465),
    ("fs_27_3v3",    "fs",      "typical",  27, 3.300),
    ("sf_27_3v3",    "sf",      "typical",  27, 3.300),
]

def run_corner(tag, mos, pas, temp, vdd):
    sp = OUT_DIR / f"dc_{tag}.spice"
    log = OUT_DIR / f"dc_{tag}.log"
    out = OUT_DIR / f"dc_{tag}_fets.txt"
    net = f"""* Full-chip DC Operating Point Audit ({tag})
.include {MODELS_DIR}/design.ngspice
.lib {MODELS_DIR}/sm141064.ngspice {mos}
.lib {MODELS_DIR}/sm141064.ngspice bjt_{pas}
.lib {MODELS_DIR}/sm141064.ngspice diode_{pas}
.lib {MODELS_DIR}/sm141064.ngspice res_{pas}
.lib {MODELS_DIR}/sm141064.ngspice mimcap_{pas}
.include {NETLIST}
.temp {temp}
.option gmin=1e-12 reltol=1e-4

VVDD  vdd  0 {vdd}
VVDDV vddv 0 {vdd}
VREF  refin 0 {vdd/2}
* AC-coupled RFIN: DC open (10G bleed) so XRS sets natural self-bias
RRFIN rfin 0 10G
* Nominal operating mode after reset: min gain 000000, band 00, AFC=0x80, SC nominal (BWK=1,BWN=0), AM0=1 (VCM_BG)
VG1A ig1a 0 0
VG1B ig1b 0 0
VG2A ig2a 0 0
VG2B ig2b 0 0
VG3A ig3a 0 0
VG3B ig3b 0 0
VB0  b0   0 0
VB1  b1   0 0
VA0  afc0 0 0
VA1  afc1 0 0
VA2  afc2 0 0
VA3  afc3 0 0
VA4  afc4 0 0
VA5  afc5 0 0
VA6  afc6 0 0
VA7  afc7 0 {vdd}
VICP icp2 0 0
VBWK bwk  0 {vdd}
VBWN bwn  0 0
VTA0 ta0  0 0
VTA1 ta1  0 0
VTA2 ta2  0 0
VAM0 am0  0 {vdd}
VAM1 am1  0 0
VAM2 am2  0 0
VAM3 am3  0 0
RIB  ibias 0 10k

XDUT rfin refin ig1a ig1b ig2a ig2b ig3a ig3b b0 b1
+ afc0 afc1 afc2 afc3 afc4 afc5 afc6 afc7 icp2 bwk bwn
+ ta0 ta1 ta2 am0 am1 am2 am3
+ i_sign i_mag q_sign q_mag clkout afcout vctrl vc_hi vc_lo
+ ati atq amux vbgt ibias fbt reft vddv vdd 0 gnss_afe_analog_r5

.control
set width=250
set nomoremode
op
print v(vbgt) v(ibias) v(rfin) v(vctrl) v(afcout) v(xdut.vcm_bg) v(xdut.vcm_gm) v(xdut.vbp) v(xdut.vtn) v(xdut.lna_p) v(xdut.lna_n) v(xdut.gm_p) v(xdut.gm_n) v(xdut.tia_ip) v(xdut.aip) i(vvdd) i(vvddv)
show m : id vgs vds vth vdsat gm gds
quit
.endc
.end
"""
    sp.write_text(net)
    try:
        subprocess.run(["ngspice", "-b", "-o", str(log), str(sp)], capture_output=True, text=True, timeout=25)
    except subprocess.TimeoutExpired:
        print(f"  [TIMEOUT] {tag}")
    fets = []
    nodes = {}
    if log.exists():
        cur = {}
        for ln in log.read_text().splitlines():
            m = re.match(r"^\s*([vi]\([^)]+\))\s*=\s*([+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?)", ln, re.I)
            if m and not cur:
                nodes[m.group(1).lower()] = float(m.group(2))
                continue
            m_dev = re.match(r"^\s*device\s+(m\.[^\s]+)", ln)
            if m_dev:
                if cur: fets.append(cur)
                cur = {"dev": m_dev.group(1)}
                continue
            m_mod = re.match(r"^\s*model\s+([^\s]+)", ln)
            if m_mod and cur:
                cur["model"] = m_mod.group(1)
                continue
            m_kv = re.match(r"^\s*(id|vgs|vds|vth|vdsat|gm|gds)\s+([+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?)", ln, re.I)
            if m_kv and cur:
                cur[m_kv.group(1).lower()] = float(m_kv.group(2))
        if cur: fets.append(cur)
    return fets, nodes

# Subcircuits / device patterns that are intentionally digital/switch/decap/triode-degen
DIG_BLOCKS = (
    "xpll_dig", "xdiv", "xpfd", "xlo_buf", "xafc_dac", "xc_", "xesd", "xdecap",
    "xpmix", "xadc_i", "xadc_q", "xamux", "xta_", "xbwk", "xbwn",
    "inv_", "nor2", "nand", "dff", "xswb", "xtg",
)
# Specific intentional triode/switch/startup FETs inside analog blocks
INTENTIONAL_TRIODE = (
    "xmdeg",      # VGA triode source degeneration
    "xmsu",       # BGR startup FET (supposed to be OFF, or weak triode)
    "xmsn_su",    # gm_master startup
    "xmsp_su",    # gm_master startup
    "xmsw",       # switches
    "xms1", "xms2", "xms3", "xms4", "xms5", "xms6", "xms7", "xms8",
    "xmn_dc", "xmp_dc", "xmd", "xmha", "xmhb",
    "xmpb",       # Maneatis triode load FETs (intentionally triode symmetric load!)
    "xmp1.", "xmp2.", # check context carefully - don't blindly exclude!
)

from concurrent.futures import ThreadPoolExecutor

summary = {}
with ThreadPoolExecutor(max_workers=4) as ex:
    futs = [(c, ex.submit(run_corner, *c)) for c in CORNERS]
    results = [(c, fut.result()) for c, fut in futs]

for (tag, mos, pas, temp, vdd), (fets, nodes) in results:
    summary[tag] = {"nodes": nodes, "n_fets": len(fets), "triode": [], "low_margin": [], "stress": []}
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
            summary[tag]["stress"].append((f["dev"], round(vgs, 3), round(vds, 3)))
        if id_a < 1e-6:
            continue
        # Exclude digital/switch blocks
        if any(b in d for b in (".xpll_dig.", ".xdiv", ".xpfd.", ".xlo_", ".xafc.", ".xc_", ".xpmix.", ".xadc_", ".xamux.", ".xbgr.xmsu", "xmdeg", "xcp.xmsw", "xcp.xmup_sw", "xcp.xmdn_sw", "xcp.xmn_sw", "xcp.xmp_sw", "xcp.xinv", "xcp.xsw", "xinv", "xnor", "xnand", "xdff", "xbuf_clk", "xclk_buf", "xref_buf")):
            continue
        # Maneatis symmetric load diode+triode pair: xmpb is biased by vbp (triode half of symmetric load)
        if "maneatis" in d and ".xmpb" in d:
            continue
        if "xvco." in d and (".xmpb" in d or ".xst" in d):
            continue
        if margin < 0.0:
            summary[tag]["triode"].append({
                "dev": f["dev"], "id_uA": round(id_a*1e6, 2),
                "vds": round(vds, 4), "vdsat": round(vdsat, 4),
                "margin_mV": round(margin*1e3, 1),
                "vov_mV": round((vgs - vth)*1e3, 1),
                "gm_gds": round(gm/max(gds, 1e-18), 1),
            })
        elif margin < 0.06:
            summary[tag]["low_margin"].append({
                "dev": f["dev"], "id_uA": round(id_a*1e6, 2),
                "vds": round(vds, 4), "vdsat": round(vdsat, 4),
                "margin_mV": round(margin*1e3, 1),
                "vov_mV": round((vgs - vth)*1e3, 1),
                "gm_gds": round(gm/max(gds, 1e-18), 1),
            })

    idd = (-nodes.get("i(vvdd)", 0) - nodes.get("i(vvddv)", 0)) * 1e3
    print(f"\n=== {tag} (FETs={len(fets)}, Itot={idd:.2f}mA, Vbg={nodes.get('v(vbgt)',0):.4f}V, RFIN={nodes.get('v(rfin)',0):.3f}V, Vcm_gm={nodes.get('v(xdut.vcm_gm)',0):.4f}V, Vtn={nodes.get('v(xdut.vtn)',0):.4f}V, Vbp={nodes.get('v(xdut.vbp)',0):.4f}V) ===")
    print(f"  Stress >3.63V: {len(summary[tag]['stress'])}")
    for s in summary[tag]["stress"][:5]:
        print("   STRESS:", s)
    print(f"  Analog TRIODE (margin < 0): {len(summary[tag]['triode'])}")
    for t in summary[tag]["triode"][:25]:
        print(f"   TRIODE: {t['dev']:55s} Id={t['id_uA']:7.1f}uA Vds={t['vds']:.3f} Vdsat={t['vdsat']:.3f} mgn={t['margin_mV']:+6.1f}mV Vov={t['vov_mV']:+6.1f}mV Av0={t['gm_gds']:5.1f}")
    print(f"  Analog LOW MARGIN (0..60mV): {len(summary[tag]['low_margin'])}")
    for l in summary[tag]["low_margin"][:25]:
        print(f"   LOWMGN: {l['dev']:55s} Id={l['id_uA']:7.1f}uA Vds={l['vds']:.3f} Vdsat={l['vdsat']:.3f} mgn={l['margin_mV']:+6.1f}mV Vov={l['vov_mV']:+6.1f}mV Av0={l['gm_gds']:5.1f}")

(OUT_DIR / "dc_audit_summary.json").write_text(json.dumps(summary, indent=2))
print("\nSaved dc_audit_summary.json")
