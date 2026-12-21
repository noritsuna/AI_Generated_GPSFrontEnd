#!/usr/bin/env python3
"""Comprehensive GF180MCU 3.143 GHz LC-VCO Circuit Verification Suite (ngspice).

Uses actual OpenEMS 3D-EM extracted 11kA inductor Yue-Wong pi-models (L1, L2, L3, L5, L7)
and GF180MCU 3.3V PDK models (nfet_03v3, pfet_03v3, cap_mim_2f0ff, cap_nmos_03v3_b) to verify:
  1. Inductor & Topology Comparison: Complementary CMOS (3.3V) vs NMOS-only (1.8V LDO)
     across L1, L2, L3, L5, L7 (capacitance budget, swing, HD2/HD3 symmetry, oxide stress).
  2. Bias Current Sweep (I-limited -> V-limited boundary) on Complementary CMOS L3.
  3. Full PVT Corner Sweep (TT 27C 3.3V, SS 85C 3.0V, FF -20C 3.6V, FS, SF) with a real
     4-bit MIM switched-cap bank + AMOS varactor verifying startup, 3.143 GHz coverage,
     and >= 20% adjacent coarse-band overlap (textbook guideline).
  4. Supply Pushing & Power-Rail Impedance Check (1 nH + 0.1 ohm bondwire + 20 pF decap).
"""
import json
import math
import os
import re
import subprocess
import tempfile
import numpy as np

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
IND_DIR = os.path.dirname(OUT_DIR)
BARE_DIR = os.path.join(IND_DIR, "teg", "bare")
PDK_DIR = "/home/noritsuna/pdk/gf180mcuD/libs.tech/ngspice"

# OpenEMS 11kA extracted pi-model parameters for our 5 main 3.14 GHz / 1.57 GHz candidates
INDUCTORS = {
    "L1": {"file": "bare_dut1_oct_3t_w10_d120_11k_2port_pi.spice", "subckt": "bare_dut1_oct_3t_w10_d120_pi", "desc": "oct 3T W10 D120"},
    "L2": {"file": "bare_dut2_oct_3t_w12_d140_11k_2port_pi.spice", "subckt": "bare_dut2_oct_3t_w12_d140_pi", "desc": "oct 3T W12 D140"},
    "L3": {"file": "bare_dut3_oct_3t_w14_d160_11k_2port_pi.spice", "subckt": "bare_dut3_oct_3t_w14_d160_pi", "desc": "oct 3T W14 D160 (Primary)"},
    "L5": {"file": "bare_dut5_oct_4t_w10_d120_11k_2port_pi.spice", "subckt": "bare_dut5_oct_4t_w10_d120_pi", "desc": "oct 4T W10 D120"},
    "L7": {"file": "bare_dut7_sq_3t_w14_d100_11k_2port_pi.spice",  "subckt": "bare_dut7_sq_3t_w14_d100_pi",  "desc": "sq  3T W14 D100"},
}


def parse_pi_spice(path: str) -> dict:
    txt = open(path).read()
    def get(pat):
        m = re.search(pat, txt)
        return float(m.group(1)) if m else 0.0
    return {
        "Rs": get(r"Rs\s+\S+\s+\S+\s+([0-9.eE+-]+)"),
        "Ls_nH": get(r"Ls\s+\S+\s+\S+\s+([0-9.eE+-]+)n"),
        "Cp_fF": get(r"Cp\s+\S+\s+\S+\s+([0-9.eE+-]+)f"),
        "Cox_fF": get(r"Cox1\s+\S+\s+\S+\s+([0-9.eE+-]+)f"),
        "Rsub": get(r"Rsub1\s+\S+\s+\S+\s+([0-9.eE+-]+)"),
        "Csub_fF": get(r"Csub1\s+\S+\s+\S+\s+([0-9.eE+-]+)f"),
    }


def mos_geom(W_um: float, nf: int, sd_um: float = 0.60) -> str:
    wf = W_um / nf
    ns = (nf // 2) + 1
    nd = (nf + 1) // 2
    as_p = wf * sd_um * ns
    ad_p = wf * sd_um * nd
    ps_u = 2.0 * (wf + sd_um) * ns
    pd_u = 2.0 * (wf + sd_um) * nd
    return f"W={W_um:.2f}u nf={nf} ad={ad_p:.3f}p as={as_p:.3f}p pd={pd_u:.3f}u ps={ps_u:.3f}u"


def run_tran_and_analyze(netlist: str, t_settle_ns: float = 11.0):
    """Run ngspice transient, dump (t, vp, vn) to a temp file, and extract f_osc, Vpp, Vmax, HD2, HD3."""
    with tempfile.NamedTemporaryFile("w", suffix=".sp", delete=False) as fsp, \
         tempfile.NamedTemporaryFile("w", suffix=".dat", delete=False) as fdat:
        dat_path = fdat.name
        fsp.write(netlist.replace("__DAT_PATH__", dat_path))
        sp_path = fsp.name
    try:
        env = dict(os.environ, OMP_NUM_THREADS="1")
        r = subprocess.run(["ngspice", "-b", sp_path], capture_output=True, text=True, check=True, env=env)
        if not os.path.exists(dat_path) or os.path.getsize(dat_path) < 100:
            return {"osc": False, "err": "no waveform output"}
        data = np.loadtxt(dat_path, skiprows=1)
        t = data[:, 0]
        vp = data[:, 1]
        vn = data[:, 2]
        vdiff = vp - vn
        mask = t >= (t_settle_ns * 1e-9)
        ts, vds, vps = t[mask], vdiff[mask], vp[mask]
        vdiff_pp = float(np.max(vds) - np.min(vds))
        vse_max = float(np.max(vps))
        vse_min = float(np.min(vps))
        vse_pp = vse_max - vse_min

        if vdiff_pp < 0.15:
            return {"osc": False, "Vdiff_pp_V": round(vdiff_pp, 4), "Vse_max_V": round(vse_max, 3)}

        # Rising zero-crossings of vdiff for exact frequency
        zc = []
        for i in range(len(vds) - 1):
            if vds[i] <= 0.0 and vds[i + 1] > 0.0:
                frac = -vds[i] / max(vds[i + 1] - vds[i], 1e-18)
                zc.append(ts[i] + frac * (ts[i + 1] - ts[i]))
        if len(zc) < 6:
            return {"osc": False, "Vdiff_pp_V": round(vdiff_pp, 4), "Vse_max_V": round(vse_max, 3)}

        periods = np.diff(zc[-min(len(zc), 16):])
        T_avg = float(np.mean(periods))
        f_osc_ghz = 1.0 / (T_avg * 1e9)

        # Uniform resampling over integer number of cycles for exact single-ended HD2 & HD3 (symmetry check!)
        n_cyc = min(10, len(zc) - 1)
        t0, t1 = zc[-n_cyc - 1], zc[-1]
        N = 2048
        tu = np.linspace(t0, t1, N, endpoint=False)
        vpu = np.interp(tu, ts, vps)
        vpu = vpu - np.mean(vpu)
        spec = np.abs(np.fft.rfft(vpu))
        h1 = max(spec[n_cyc], 1e-12)
        h2 = spec[2 * n_cyc] if 2 * n_cyc < len(spec) else 1e-12
        h3 = spec[3 * n_cyc] if 3 * n_cyc < len(spec) else 1e-12
        hd2_db = 20.0 * math.log10(max(h2 / h1, 1e-9))
        hd3_db = 20.0 * math.log10(max(h3 / h1, 1e-9))

        # Parse tail DC current from stdout if printed
        id_ma = None
        m = re.search(r"IDD_MA\s+([0-9.eE+-]+)", r.stdout)
        if m:
            id_ma = abs(float(m.group(1)))

        return {
            "osc": True,
            "f_osc_GHz": round(f_osc_ghz, 4),
            "Vdiff_pp_V": round(vdiff_pp, 3),
            "Vse_pp_V": round(vse_pp, 3),
            "Vse_min_V": round(vse_min, 3),
            "Vse_max_V": round(vse_max, 3),
            "HD2_se_dBc": round(hd2_db, 1),
            "HD3_se_dBc": round(hd3_db, 1),
            "Idd_mA": round(id_ma, 3) if id_ma is not None else None,
        }
    finally:
        for p in (sp_path, dat_path):
            if os.path.exists(p):
                os.unlink(p)


def build_comp_cmos_netlist(
    ind_key: str,
    corner: str = "typical",
    temp_c: float = 27.0,
    vdd: float = 3.3,
    itail_ma: float = 3.0,
    wn_um: float = 36.0,
    wp_um: float = 110.0,
    c_fixed_ff: float = 0.0,
    sc_code: int = -1,       # -1 = use simple c_fixed_ff; 0..15 = real 4-bit MIM SC bank + AMOS varactor
    vtune: float = 1.65,
    add_pkg_z: bool = False,
    c_tail_pf: float = 0.0,
    t_stop_ns: float = 19.0,
):
    """Build Complementary CMOS (NMOS+PMOS cross-coupled) LC-VCO with GF180MCU 3.3V models."""
    ind = INDUCTORS[ind_key]
    pi = parse_pi_spice(os.path.join(BARE_DIR, ind["file"]))
    # Double-sided gate poly contact R_g ~ Rsh*Wf/(12*L*nf) with Rsh_poly ~ 10 ohm/sq, Wf~5u, L=0.28u
    nf_n = max(4, int(round(wn_um / 4.5)) // 2 * 2)
    nf_p = max(8, int(round(wp_um / 5.0)) // 2 * 2)
    rg_n = max(0.5, 10.0 * (wn_um / nf_n) / (12.0 * 0.28 * nf_n))
    rg_p = max(0.5, 10.0 * (wp_um / nf_p) / (12.0 * 0.28 * nf_p))

    # Realistic ÷2 divider buffer load + layout routing parasitic (~80 fF diff total = 160 fF SE per side)
    c_load_se = 160.0  # fF single-ended -> 80 fF differential

    # Power rail: ideal or textbook 1 nH + 0.1 ohm bondwire + 20 pF on-chip decap
    if add_pkg_z:
        pwr = f"""Vdd_ext vdd_ext 0 DC {vdd}
Lpkg vdd_ext vdd_r 1n
Rpkg vdd_r vdd 0.1
Cdecap vdd 0 20p
Rdecap_esr vdd 0 1e6"""
    else:
        pwr = f"Vdd_ext vdd 0 DC {vdd}"

    # Long-L (0.80 um) NMOS tail current mirror biased by reference current itail_ma
    # Reference ratio 1:10 (Iref = itail/10, W_ref = 12u, W_tail = 120u, L = 0.80u -> Veff ~ 0.28V, ro high!)
    tail_ckt = f"""Iref vdd vb_tail DC {itail_ma/10.0:.4f}m
XMref  vb_tail vb_tail 0 0 nfet_03v3 {mos_geom(12.0, 2)} L=0.80u
XMtail ntail   vb_tail 0 0 nfet_03v3 {mos_geom(120.0, 20)} L=0.80u"""
    if c_tail_pf > 0.0:
        tail_ckt += f"\nCtail ntail 0 {c_tail_pf:.2f}p"

    # Tank tuning network: either simple differential cap or real 4-bit MIM SC bank + AMOS varactor
    if sc_code < 0:
        tune_ckt = f"Cdiff_ext vp vn {max(c_fixed_ff, 0.1):.2f}f"
    else:
        # Textbook-compliant 4-bit binary-weighted MIM switched-cap bank + AMOS varactor:
        # - Differential cap_nmos_03v3_b AMOS varactor (16 fingers of W=5u, L=0.5u per side -> ~60 fF diff range)
        # - 4-bit MIM SC bank: unit C_se = 5.0u x 5.0u (50 fF) -> C_diff(LSB) = 25 fF (total 375 fF diff span)
        # - Wide low-Ron differential NMOS switch (W_sw = 20u * 2^k, L=0.28u -> Ron~22 ohm, Q_sc > 32 @ 3.14 GHz!)
        # - Reverse-biased OFF state: Rbp/Rbn tie scp/scn to 0V when ON (virtual AC GND) and VDD when OFF
        #   so S/D-to-substrate junction diodes NEVER forward-bias under +/-1.5V RF swing!
        lines = [f"Vtune vt 0 DC {vtune:.3f}"]
        for i in range(16):
            lines.append(f"XVARP{i} vp vt cap_nmos_03v3_b c_length=0.5u c_width=5.0u")
            lines.append(f"XVARN{i} vn vt cap_nmos_03v3_b c_length=0.5u c_width=5.0u")
        for bit in range(4):
            mult = 1 << bit
            is_on = bool((sc_code >> bit) & 1)
            vctrl = vdd if is_on else 0.0
            vbias_sd = 0.0 if is_on else vdd  # ON -> 0V (max Vgs); OFF -> VDD (reverse-bias junction diodes!)
            w_sw = 20.0 * mult
            nf_sw = max(4, int(round(w_sw / 5.0)))
            lines.append(f"Vsw{bit} ctrl{bit} 0 DC {vctrl:.3f}")
            lines.append(f"Vsd{bit} sdb{bit} 0 DC {vbias_sd:.3f}")
            for u in range(mult):
                lines.append(f"XCP{bit}_{u} vp scp{bit} cap_mim_2f0_m4m5_noshield c_length=5.0u c_width=5.0u")
                lines.append(f"XCN{bit}_{u} vn scn{bit} cap_mim_2f0_m4m5_noshield c_length=5.0u c_width=5.0u")
            lines.append(f"XMSW{bit} scp{bit} ctrl{bit} scn{bit} 0 nfet_03v3 {mos_geom(w_sw, nf_sw)} L=0.28u")
            lines.append(f"Rbp{bit} scp{bit} sdb{bit} 100k")
            lines.append(f"Rbn{bit} scn{bit} sdb{bit} 100k")
        if c_fixed_ff > 0.0:
            lines.append(f"Ctrim vp vn {c_fixed_ff:.2f}f")
        tune_ckt = "\n".join(lines)

    pass_corner = corner if corner in ("typical", "ss", "ff") else "typical"
    # Split symmetric inductor pi-model (exact match to OpenEMS 2-port pi model across vp, vn)
    net = f"""* GF180MCU Complementary CMOS LC-VCO ({ind_key}, {corner}, T={temp_c}C, VDD={vdd}V)
.include {PDK_DIR}/design.ngspice
.lib {PDK_DIR}/sm141064.ngspice {corner}
.lib {PDK_DIR}/sm141064.ngspice mimcap_{pass_corner}
.lib {PDK_DIR}/sm141064.ngspice moscap_{pass_corner}
.include {os.path.join(BARE_DIR, ind['file'])}
.temp {temp_c}

{pwr}
{tail_ckt}

* OpenEMS 11kA Extracted Inductor ({ind['desc']})
XLIND vp vn 0 {ind['subckt']}

* Cross-coupled NMOS pair (L=0.28u min-L, double-sided gate Rg)
Rgn1 vn gn1 {rg_n:.2f}
Rgn2 vp gn2 {rg_n:.2f}
XMN1 vp gn1 ntail 0 nfet_03v3 {mos_geom(wn_um, nf_n)} L=0.28u
XMN2 vn gn2 ntail 0 nfet_03v3 {mos_geom(wn_um, nf_n)} L=0.28u

* Cross-coupled PMOS pair (L=0.28u min-L, Wp/Wn ~ 3.0x for gm_p = gm_n waveform symmetry!)
Rgp1 vn gp1 {rg_p:.2f}
Rgp2 vp gp2 {rg_p:.2f}
XMP1 vp gp1 vdd vdd pfet_03v3 {mos_geom(wp_um, nf_p)} L=0.28u
XMP2 vn gp2 vdd vdd pfet_03v3 {mos_geom(wp_um, nf_p)} L=0.28u

* Divider buffer load + routing wiring parasitic (80 fF differential = 160 fF SE per side)
Cloadp vp 0 {c_load_se:.1f}f
Cloadn vn 0 {c_load_se:.1f}f

* Tuning network
{tune_ckt}

* Asymmetric startup kick pulse (100 uA for 100 ps -> verifies reliable oscillation startup!)
Ikick vp vn PULSE(0 100u 0.2n 10p 10p 100p 100n)

.control
set noaskquit
set num_threads=1
set wr_singlescale
set wr_vecnames
tran 12p {t_stop_ns}n 0 12p uic
meas tran idd_ss AVG i(Vdd_ext) FROM=11n TO={t_stop_ns}n
let idd_avg = -idd_ss * 1e3
echo "IDD_MA $&idd_avg"
wrdata __DAT_PATH__ v(vp) v(vn)
.endc
.end
"""
    return net


def build_nmos_only_netlist(
    ind_key: str,
    corner: str = "typical",
    temp_c: float = 27.0,
    vdd: float = 1.8,     # Regulated 1.8V LDO to keep 2*VDD peak safely < 3.63V oxide limit!
    itail_ma: float = 5.0,
    wn_um: float = 64.0,
    c_fixed_ff: float = 0.0,
    t_stop_ns: float = 22.0,
):
    """Build NMOS-only LC-VCO with CT tied to VDD (1.8V LDO for 3.3V oxide safety)."""
    ind = INDUCTORS[ind_key]
    pi = parse_pi_spice(os.path.join(BARE_DIR, ind["file"]))
    nf_n = max(4, int(round(wn_um / 4.5)) // 2 * 2)
    rg_n = max(0.5, 10.0 * (wn_um / nf_n) / (12.0 * 0.28 * nf_n))
    c_load_se = 160.0  # 80 fF diff buffer + layout parasitic

    # Split pi-model symmetrically around Center Tap (ct = vdd): each half has Ls/2, Rs/2
    net = f"""* GF180MCU NMOS-only LC-VCO ({ind_key}, {corner}, T={temp_c}C, VDD_LDO={vdd}V)
.include {PDK_DIR}/design.ngspice
.lib {PDK_DIR}/sm141064.ngspice {corner}
.temp {temp_c}

Vdd_ext vdd 0 DC {vdd}
Iref vdd vb_tail DC {itail_ma/10.0:.4f}m
XMref  vb_tail vb_tail 0 0 nfet_03v3 {mos_geom(16.0, 4)} L=0.80u
XMtail ntail   vb_tail 0 0 nfet_03v3 {mos_geom(160.0, 32)} L=0.80u

* Symmetric CT-split OpenEMS 11kA Inductor ({ind['desc']})
Rs1 vp n1 {pi['Rs']/2:.4f}
Ls1 n1 vdd {pi['Ls_nH']/2:.4f}n
Rs2 vn n2 {pi['Rs']/2:.4f}
Ls2 n2 vdd {pi['Ls_nH']/2:.4f}n
Cp  vp vn {pi['Cp_fF']:.2f}f
Cox1 vp ns1 {pi['Cox_fF']:.2f}f
Rsub1 ns1 0 {pi['Rsub']:.1f}
Csub1 ns1 0 {pi['Csub_fF']:.2f}f
Cox2 vn ns2 {pi['Cox_fF']:.2f}f
Rsub2 ns2 0 {pi['Rsub']:.1f}
Csub2 ns2 0 {pi['Csub_fF']:.2f}f

* Cross-coupled NMOS pair (L=0.28u min-L)
Rgn1 vn gn1 {rg_n:.2f}
Rgn2 vp gn2 {rg_n:.2f}
XMN1 vp gn1 ntail 0 nfet_03v3 {mos_geom(wn_um, nf_n)} L=0.28u
XMN2 vn gn2 ntail 0 nfet_03v3 {mos_geom(wn_um, nf_n)} L=0.28u

Cloadp vp 0 {c_load_se:.1f}f
Cloadn vn 0 {c_load_se:.1f}f
Cdiff_ext vp vn {max(c_fixed_ff, 0.1):.2f}f
Ikick vp vn PULSE(0 100u 0.2n 10p 10p 100p 100n)

.control
set noaskquit
set num_threads=1
set wr_singlescale
set wr_vecnames
tran 12p {t_stop_ns}n 0 12p uic
meas tran idd_ss AVG i(Vdd_ext) FROM=11n TO={t_stop_ns}n
let idd_avg = -idd_ss * 1e3
echo "IDD_MA $&idd_avg"
wrdata __DAT_PATH__ v(vp) v(vn)
.endc
.end
"""
    return net


def check_varactor_b():
    """Verify cap_nmos_03v3_b C-V curve centered around Vcm=1.65V."""
    vt_list = [0.0, 0.5, 1.0, 1.3, 1.65, 2.0, 2.3, 2.8, 3.3]
    insts = "\n".join(f"XVAR{i} g vt cap_nmos_03v3_b c_length=0.5u c_width=5.0u" for i in range(14))
    net = f"""* cap_nmos_03v3_b AMOS C-V at 3.143 GHz
.include {PDK_DIR}/design.ngspice
.lib {PDK_DIR}/sm141064.ngspice typical
.lib {PDK_DIR}/sm141064.ngspice moscap_typical
.param vt_dc=1.65
Vg g 0 DC 1.65 AC 1
Vtune vt 0 DC {{vt_dc}}
{insts}
.control
set noaskquit
foreach vt {' '.join(f'{x:.2f}' for x in vt_list)}
  alterparam vt_dc=$vt
  reset
  ac lin 3 3.133g 3.153g
  let c_ff = imag(-i(Vg)[1]) / (2 * 3.14159265 * 3.143e9) * 1e15
  echo "CVB $vt $&c_ff"
end
.endc
.end
"""
    with tempfile.NamedTemporaryFile("w", suffix=".sp", delete=False) as f:
        f.write(net)
        p = f.name
    try:
        env = dict(os.environ, OMP_NUM_THREADS="1")
        out = subprocess.run(["ngspice", "-b", p], capture_output=True, text=True, check=True, env=env).stdout
    finally:
        os.unlink(p)
    rows = []
    for line in out.splitlines():
        m = re.match(r"CVB\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)", line.strip())
        if m:
            rows.append((float(m.group(1)), float(m.group(2))))
    return rows


def main():
    results = {}

    print("=" * 100)
    print("0. GF180MCU cap_nmos_03v3_b (AMOS Varactor, 14 x 5u x 0.5u, Vcm=1.65V @ 3.143 GHz)")
    print("=" * 100)
    cvb = check_varactor_b()
    results["amos_varactor_b_14x"] = [{"Vtune_V": v, "C_se_fF": round(c, 2), "C_diff_fF": round(c/2, 2)} for v, c in cvb]
    for v, c in cvb:
        print(f"  Vtune={v:4.2f} V -> C_se = {c:6.2f} fF  (C_diff = {c/2:5.2f} fF)")

    print("\n" + "=" * 100)
    print("1. Inductor & Topology Capacitance Budget + Oscillation Comparison (11kA OpenEMS Models, TT 27C)")
    print("=" * 100)
    ind_comp = []
    f_tgt = 3.142656  # 2 * 1.571328 GHz (GPS L1 / Galileo E1 2xLO)
    for key in ("L1", "L2", "L3", "L5", "L7"):
        pi = parse_pi_spice(os.path.join(BARE_DIR, INDUCTORS[key]["file"]))
        # Measure natural f_max (with C_diff_ext = 0, i.e., MOS + coil + 80fF buf/wire only!)
        res_cmos_max = run_tran_and_analyze(build_comp_cmos_netlist(key, c_fixed_ff=0.0, itail_ma=3.0, wn_um=36.0, wp_um=110.0))
        res_nmos_max = run_tran_and_analyze(build_nmos_only_netlist(key, c_fixed_ff=0.0, itail_ma=5.0, wn_um=64.0, vdd=1.8))

        # Compute available tuning capacitance budget C_tune_avail = C_req(3.143G) - C_fixed_parasitic
        L_eff_nh = pi["Ls_nH"]
        c_req_ff = 1.0 / ((2 * math.pi * f_tgt * 1e9) ** 2 * (L_eff_nh * 1e-9)) * 1e15
        def avail_c(res):
            if not res["osc"]:
                return None
            c_par = 1.0 / ((2 * math.pi * res["f_osc_GHz"] * 1e9) ** 2 * (L_eff_nh * 1e-9)) * 1e15
            return round(c_req_ff - c_par, 1)

        c_av_cmos = avail_c(res_cmos_max)
        c_av_nmos = avail_c(res_nmos_max)
        row = {
            "ind": key,
            "desc": INDUCTORS[key]["desc"],
            "Ls_nH": pi["Ls_nH"],
            "Rs_ohm": pi["Rs"],
            "C_req_3p14G_fF": round(c_req_ff, 1),
            "comp_cmos_fmax_GHz": res_cmos_max.get("f_osc_GHz"),
            "comp_cmos_Cavail_fF": c_av_cmos,
            "comp_cmos_Vdiff_pp": res_cmos_max.get("Vdiff_pp_V"),
            "comp_cmos_Vmax": res_cmos_max.get("Vse_max_V"),
            "comp_cmos_HD2_dBc": res_cmos_max.get("HD2_se_dBc"),
            "nmos_ldo1v8_fmax_GHz": res_nmos_max.get("f_osc_GHz"),
            "nmos_ldo1v8_Cavail_fF": c_av_nmos,
            "nmos_ldo1v8_Vdiff_pp": res_nmos_max.get("Vdiff_pp_V"),
            "nmos_ldo1v8_Vmax": res_nmos_max.get("Vse_max_V"),
            "nmos_ldo1v8_HD2_dBc": res_nmos_max.get("HD2_se_dBc"),
        }
        ind_comp.append(row)
        print(f"  {key} ({pi['Ls_nH']:.2f}nH, Rs={pi['Rs']:.2f}ohm, Creq={c_req_ff:6.0f}fF):")
        print(f"    Comp CMOS (3.3V, 3mA): fmax={row['comp_cmos_fmax_GHz']} GHz | Cavail={c_av_cmos} fF | "
              f"Vdiff={row['comp_cmos_Vdiff_pp']} Vpp | Vmax={row['comp_cmos_Vmax']} V | HD2={row['comp_cmos_HD2_dBc']} dBc")
        print(f"    NMOS-only (1.8V, 5mA): fmax={row['nmos_ldo1v8_fmax_GHz']} GHz | Cavail={c_av_nmos} fF | "
              f"Vdiff={row['nmos_ldo1v8_Vdiff_pp']} Vpp | Vmax={row['nmos_ldo1v8_Vmax']} V | HD2={row['nmos_ldo1v8_HD2_dBc']} dBc")
    results["inductor_topology_comparison"] = ind_comp

    # Select best Complementary CMOS inductor & tune C_fixed for 3.143 GHz for bias sweep
    # Use L3 (primary candidate) AND also verify L2 if L3 tuning budget is tighter
    print("\n" + "=" * 100)
    print("2. Complementary CMOS LC-VCO (L3, 3.3V) I-Limited -> V-Limited Bias Current Sweep")
    print("=" * 100)
    bias_sweep = []
    # Find C_fixed_ff that puts L3 at ~3.143 GHz at Itail=3mA
    l3_row = [r for r in ind_comp if r["ind"] == "L3"][0]
    c_tune_l3 = max(100.0, (l3_row["comp_cmos_Cavail_fF"] or 450.0))
    for itail in (1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0):
        res = run_tran_and_analyze(build_comp_cmos_netlist("L3", itail_ma=itail, c_fixed_ff=c_tune_l3))
        res["Itail_mA"] = itail
        bias_sweep.append(res)
        if res["osc"]:
            print(f"  Itail={itail:3.1f} mA | Idd={res['Idd_mA']:.2f} mA | f={res['f_osc_GHz']:.4f} GHz | "
                  f"Vdiff={res['Vdiff_pp_V']:.3f} Vpp | Vse=[{res['Vse_min_V']:.2f}, {res['Vse_max_V']:.2f}] V | "
                  f"HD2={res['HD2_se_dBc']:+.1f} dBc | HD3={res['HD3_se_dBc']:+.1f} dBc")
        else:
            print(f"  Itail={itail:3.1f} mA | NO OSCILLATION (Vdiff={res.get('Vdiff_pp_V')} V)")
    results["bias_sweep_L3_comp_cmos"] = bias_sweep

    print("\n" + "=" * 100)
    print("3. Full PVT Corner & 4-bit MIM SC-Bank + AMOS Varactor Overlap Check (L3, Comp CMOS, Wn=48u/Wp=148u, Itail=4.0mA)")
    print("=" * 100)
    wn_pvt, wp_pvt, itail_pvt = 48.0, 148.0, 4.0
    c_trim = 240.0
    r_mid = run_tran_and_analyze(build_comp_cmos_netlist(
        "L3", itail_ma=itail_pvt, wn_um=wn_pvt, wp_um=wp_pvt, sc_code=7, vtune=1.65, c_fixed_ff=c_trim
    ))
    if r_mid["osc"]:
        L3_nh = parse_pi_spice(os.path.join(BARE_DIR, INDUCTORS["L3"]["file"]))["Ls_nH"]
        c_now = 1.0 / ((2 * math.pi * r_mid["f_osc_GHz"] * 1e9) ** 2 * L3_nh * 1e-9) * 1e15
        c_tgt = 1.0 / ((2 * math.pi * f_tgt * 1e9) ** 2 * L3_nh * 1e-9) * 1e15
        c_trim = max(0.0, c_trim + (c_tgt - c_now))
    print(f"  Calibrated fixed trim cap C_trim = {c_trim:.1f} fF")

    # 3a. Adjacent coarse-code overlap check at TT 27C 3.3V (codes 0, 6, 7, 8, 15 at Vtune=0.3V vs 3.0V)
    overlap_data = []
    for code in (0, 6, 7, 8, 15):
        r_lo = run_tran_and_analyze(build_comp_cmos_netlist(
            "L3", itail_ma=itail_pvt, wn_um=wn_pvt, wp_um=wp_pvt, sc_code=code, vtune=0.3, c_fixed_ff=c_trim
        ))
        r_hi = run_tran_and_analyze(build_comp_cmos_netlist(
            "L3", itail_ma=itail_pvt, wn_um=wn_pvt, wp_um=wp_pvt, sc_code=code, vtune=3.0, c_fixed_ff=c_trim
        ))
        f_min = min(r_lo.get("f_osc_GHz", 0), r_hi.get("f_osc_GHz", 0))
        f_max = max(r_lo.get("f_osc_GHz", 0), r_hi.get("f_osc_GHz", 0))
        overlap_data.append({"code": code, "f_min_GHz": f_min, "f_max_GHz": f_max,
                             "span_MHz": round((f_max - f_min) * 1000.0, 1),
                             "Vdiff_pp_lo": r_lo.get("Vdiff_pp_V"), "Vdiff_pp_hi": r_hi.get("Vdiff_pp_V")})
        print(f"  TT Code={code:2d}: f = [{f_min:.4f}, {f_max:.4f}] GHz (varactor span = {(f_max-f_min)*1000:5.1f} MHz) | "
              f"Vdiff = {r_lo.get('Vdiff_pp_V')}/{r_hi.get('Vdiff_pp_V')} Vpp")

    c6, c7, c8 = overlap_data[1], overlap_data[2], overlap_data[3]
    ov_67_mhz = (c7["f_max_GHz"] - c6["f_min_GHz"]) * 1000.0
    ov_67_pct = (ov_67_mhz / max(c7["span_MHz"], 1e-6)) * 100.0
    ov_78_mhz = (c8["f_max_GHz"] - c7["f_min_GHz"]) * 1000.0
    ov_78_pct = (ov_78_mhz / max(c7["span_MHz"], 1e-6)) * 100.0
    print(f"  => Adjacent-Band Overlap: Code 6/7 = {ov_67_mhz:+.1f} MHz ({ov_67_pct:+.1f}% of band) | "
          f"Code 7/8 = {ov_78_mhz:+.1f} MHz ({ov_78_pct:+.1f}% of band)  [Textbook req >= 20%]")
    print(f"  => Full 4-bit Tuning Range (TT): {overlap_data[4]['f_min_GHz']:.3f} .. {overlap_data[0]['f_max_GHz']:.3f} GHz "
          f"({(overlap_data[0]['f_max_GHz']-overlap_data[4]['f_min_GHz'])/f_tgt*100:.1f}%)")
    results["sc_bank_overlap_TT"] = {
        "C_trim_fF": round(c_trim, 1),
        "bands": overlap_data,
        "overlap_6_7_MHz": round(ov_67_mhz, 1),
        "overlap_6_7_pct": round(ov_67_pct, 1),
        "overlap_7_8_MHz": round(ov_78_mhz, 1),
        "overlap_7_8_pct": round(ov_78_pct, 1),
    }

    # 3b. PVT Corners (TT, SS 85C 3.0V, FF -20C 3.6V, FS, SF): check f_min (code=15, vt=0.3) and f_max (code=0, vt=3.0) + mid startup
    pvt_corners = [
        ("TT_27C_3p3V", "typical",  27.0, 3.3),
        ("SS_85C_3p0V", "ss",       85.0, 3.0),
        ("FF_-20C_3p6V", "ff",     -20.0, 3.6),
        ("FS_27C_3p3V", "fs",       27.0, 3.3),
        ("SF_27C_3p3V", "sf",       27.0, 3.3),
    ]
    pvt_results = []
    for label, corner, tc, vdd in pvt_corners:
        r_mid = run_tran_and_analyze(build_comp_cmos_netlist(
            "L3", corner=corner, temp_c=tc, vdd=vdd, itail_ma=itail_pvt, wn_um=wn_pvt, wp_um=wp_pvt,
            sc_code=7, vtune=vdd/2, c_fixed_ff=c_trim
        ))
        r_hi  = run_tran_and_analyze(build_comp_cmos_netlist(
            "L3", corner=corner, temp_c=tc, vdd=vdd, itail_ma=itail_pvt, wn_um=wn_pvt, wp_um=wp_pvt,
            sc_code=0, vtune=vdd-0.3, c_fixed_ff=c_trim
        ))
        r_lo  = run_tran_and_analyze(build_comp_cmos_netlist(
            "L3", corner=corner, temp_c=tc, vdd=vdd, itail_ma=itail_pvt, wn_um=wn_pvt, wp_um=wp_pvt,
            sc_code=15, vtune=0.3, c_fixed_ff=c_trim
        ))
        f_lo = r_lo.get("f_osc_GHz")
        f_hi = r_hi.get("f_osc_GHz")
        covers = bool(r_mid["osc"] and f_lo and f_hi and (f_lo < f_tgt < f_hi))
        row = {
            "corner": label,
            "mid_osc": r_mid["osc"],
            "mid_f_GHz": r_mid.get("f_osc_GHz"),
            "mid_Vdiff_pp": r_mid.get("Vdiff_pp_V"),
            "mid_Vmax_V": r_mid.get("Vse_max_V"),
            "mid_HD2_dBc": r_mid.get("HD2_se_dBc"),
            "f_min_GHz": f_lo,
            "f_max_GHz": f_hi,
            "covers_3p143G": covers,
        }
        pvt_results.append(row)
        print(f"  {label:14s}: osc={str(row['mid_osc']):5s} | range=[{f_lo}, {f_hi}] GHz (covers 3.143G={covers}) | "
              f"mid Vdiff={row['mid_Vdiff_pp']} Vpp | Vmax={row['mid_Vmax_V']} V | HD2={row['mid_HD2_dBc']} dBc")
    results["pvt_corners_L3_comp_cmos"] = pvt_results

    print("\n" + "=" * 100)
    print("4. Supply Pushing & Power-Rail Impedance Check (L_pkg=1nH + R_pkg=0.1ohm + C_decap=20pF)")
    print("=" * 100)
    push_res = {}
    for cfg_name, add_pkg, c_tail in (
        ("ideal_vdd_no_ctail", False, 0.0),
        ("pkg1nH_0p1ohm_decap20p_no_ctail", True, 0.0),
        ("pkg1nH_0p1ohm_decap20p_ctail2p", True, 2.0),
    ):
        pts = []
        for vdd_p in (3.15, 3.30, 3.45):
            r = run_tran_and_analyze(build_comp_cmos_netlist(
                "L3", corner="typical", temp_c=27.0, vdd=vdd_p, itail_ma=3.5,
                c_fixed_ff=c_tune_l3, add_pkg_z=add_pkg, c_tail_pf=c_tail
            ))
            pts.append((vdd_p, r["f_osc_GHz"], r["Vdiff_pp_V"], r["HD2_se_dBc"]))
        k_push_mhz_v = (pts[2][1] - pts[0][1]) * 1000.0 / (3.45 - 3.15)
        push_res[cfg_name] = {
            "f_3p15V_GHz": pts[0][1], "f_3p30V_GHz": pts[1][1], "f_3p45V_GHz": pts[2][1],
            "K_push_MHz_per_V": round(k_push_mhz_v, 1),
            "Vdiff_pp_3p30V": pts[1][2], "HD2_dBc_3p30V": pts[1][3],
        }
        print(f"  {cfg_name:34s}: K_push = {k_push_mhz_v:+6.1f} MHz/V | "
              f"f(3.3V)={pts[1][1]:.4f} GHz | Vdiff={pts[1][2]:.3f} Vpp | HD2={pts[1][3]:+.1f} dBc")
    results["supply_pushing_L3"] = push_res

    out_json = os.path.join(OUT_DIR, "lcvco_verify_results.json")
    with open(out_json, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\n[OK] Saved {out_json}")


if __name__ == "__main__":
    main()
