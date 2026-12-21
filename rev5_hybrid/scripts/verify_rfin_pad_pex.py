"""Verify RF input matching (S11), LNA gain, and RF FE conversion gain with:
- Realistic bondwire inductance L_bw (0, 1.0, 1.5, 2.0, 2.5 nH; R_s from Q=40 @ 1.575 GHz)
- Foundry pad gf180mcu_fd_io__asig_5p0 (Magic-extracted 329.3 fF metal/plate C + 4x nd2ps + 4x pd2nw ESD diodes)
- Odb.GnssAnalogStraps 8x parallel Metal2 straps (2.54 um x 308.7 um x 8 -> 1.37 ohm, 150 fF pi-model)
- Macro top-level RFIN M5 feed (0.3 ohm, 15 fF)
- Magic RC-extracted lna_nc_r5 + rf_gm (+ optional pmix_iq + 2x tia_if transient CG)
- Also tests a simple external 2-element L-match (series L_ext + shunt C_ext or series L_bw resonance) for board design.
"""
import os, sys, math, subprocess, tempfile, re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import run_r5
from verify_pex_blocks import load_pex, inst_pex
NG = "ngspice"

F0 = 1575.42e6


def run_ac_case(corner, l_bw_nh, c_ext_pf=0.0, l_ext_nh=0.0, with_pad=True):
    inc, vdd = run_r5.model_inc(corner)
    lna_t, lna_p = load_pex("lna_nc_r5")
    gm_t, gm_p = load_pex("rf_gm")
    pm_lna = {"VDD": "vdd", "VSS": "0", "RFIN": "rfin_mac", "IREF": "ilna", "OUTP": "lna_p", "OUTN": "lna_n"}
    pm_gm = {"VDD": "vdd", "VSS": "0", "INP": "lna_p", "INN": "lna_n", "IREF": "igm", "OUTP": "gm_p", "OUTN": "gm_n"}

    # Bondwire series resistance (Q=40 at 1.57542 GHz)
    w0 = 2 * math.pi * F0
    r_bw = (w0 * l_bw_nh * 1e-9 / 40.0) if l_bw_nh > 0 else 1e-3
    r_ext = (w0 * l_ext_nh * 1e-9 / 35.0) if l_ext_nh > 0 else 1e-3

    # Optional external shunt C + series L match on PCB before bondwire
    ext_net = []
    node = "rf_ac"
    if c_ext_pf > 0:
        ext_net.append(f"CEXT {node} 0 {c_ext_pf}p")
    if l_ext_nh > 0:
        ext_net.append(f"LEXT {node} rf_ext_m {l_ext_nh}n")
        ext_net.append(f"REXT rf_ext_m rf_pcb {r_ext:.4f}")
        node = "rf_pcb"

    # Bondwire
    if l_bw_nh > 0:
        ext_net.append(f"LBW {node} rf_bw_m {l_bw_nh}n")
        ext_net.append(f"RBW rf_bw_m rf_pad {r_bw:.4f}")
    else:
        ext_net.append(f"RBW {node} rf_pad 1e-3")

    if with_pad:
        pad_net = """
* gf180mcu_fd_io__asig_5p0 extracted plate/routing C + foundry ESD diodes
CPAD_M rf_pad 0 329.3f
D_ESD_N 0 rf_pad diode_nd2ps_06v0 m=4 area=150p pj=106u
D_ESD_P rf_pad vdd diode_pd2nw_06v0 m=4 area=150p pj=106u
* Odb.GnssAnalogStraps: 8x parallel M2 (2.54 x 308.7 um) -> 1.37 ohm, 150 fF pi-model
CSTRAP1 rf_pad 0 75f
RSTRAP rf_pad rfin_pin 1.37
CSTRAP2 rfin_pin 0 75f
* Macro internal M5 RFIN feed to lna_nc_r5
RM5 rfin_pin rfin_mac 0.30
CM5 rfin_mac 0 15f
"""
    else:
        pad_net = "RSHORT rf_pad rfin_mac 1e-3\n"

    sp = f"""* RFIN pad + strap + bondwire + lna_nc_r5 + rf_gm PEX AC
{inc}
{lna_t}
{gm_t}
VDD vdd 0 {vdd}
VVCM vcm 0 1.15
IB1 vdd ilna 50u
IB2 vdd igm 50u
VRF rfsrc 0 dc 0 ac 1
RS rfsrc rf_ac0 50
CAC rf_ac0 rf_ac 100p
{chr(10).join(ext_net)}
{pad_net}
{inst_pex('LNA', 'lna_nc_r5', pm_lna, lna_p)}
{inst_pex('GM', 'rf_gm', pm_gm, gm_p)}
.control
set num_threads=2
ac lin 201 1.0G 2.2G
let vin = v(rf_ac0)
let s11 = db(2*vin - 1)
let zin = 50 * vin / (1 - vin)
let re_z = real(zin)
let im_z = imag(zin)
let vg_sys = db((v(lna_p) - v(lna_n)) / (0.5))
let vg_int = db((v(lna_p) - v(lna_n)) / v(rfin_mac))
meas ac s11_f0 find s11 at=1575.42Meg
meas ac re_f0 find re_z at=1575.42Meg
meas ac im_f0 find im_z at=1575.42Meg
meas ac vg_sys_f0 find vg_sys at=1575.42Meg
meas ac vg_int_f0 find vg_int at=1575.42Meg
meas ac s11_min min s11 from=1.0G to=2.2G
meas ac f_s11_min when s11=s11_min
quit
.endc
.end
"""
    with tempfile.NamedTemporaryFile("w", suffix=".cir", delete=False) as f:
        f.write(sp)
        fn = f.name
    try:
        out = subprocess.check_output([NG, "-b", fn], stderr=subprocess.STDOUT, text=True)
    finally:
        os.unlink(fn)
    res = {}
    for k in ("s11_f0", "re_f0", "im_f0", "vg_sys_f0", "vg_int_f0", "s11_min", "f_s11_min"):
        m = re.search(rf"^{k}\s*=\s*([-+0-9.eE]+)", out, re.M)
        res[k] = float(m.group(1)) if m else float("nan")
    return res


def run_tran_cg(corner, l_bw_nh, c_ext_pf=0.0, l_ext_nh=0.0):
    inc, vdd = run_r5.model_inc(corner)
    lna_t, lna_p = load_pex("lna_nc_r5")
    gm_t, gm_p = load_pex("rf_gm")
    mix_t, mix_p = load_pex("pmix_iq")
    tia_t, tia_p = load_pex("tia_if")
    pm_lna = {"VDD": "vdd", "VSS": "0", "RFIN": "rfin_mac", "IREF": "ilna", "OUTP": "lna_p", "OUTN": "lna_n"}
    pm_gm = {"VDD": "vdd", "VSS": "0", "INP": "lna_p", "INN": "lna_n", "IREF": "igm", "OUTP": "gm_p", "OUTN": "gm_n"}
    pm_mix = {"VDD": "vdd", "VSS": "0", "RFP": "gm_p", "RFN": "gm_n", "IFIP": "if_ip", "IFIN": "if_in",
              "IFQP": "if_qp", "IFQN": "if_qn", **{f"P{k}": f"p{k}" for k in range(8)}}
    pm_ti = {"VDD": "vdd", "VSS": "0", "INP": "if_ip", "INN": "if_in", "IREF": "itiai", "VCM": "vcm", "OUTP": "ti_p", "OUTN": "ti_n"}
    pm_tq = {"VDD": "vdd", "VSS": "0", "INP": "if_qp", "INN": "if_qn", "IREF": "itiaq", "VCM": "vcm", "OUTP": "tq_p", "OUTN": "tq_n"}

    w0 = 2 * math.pi * F0
    r_bw = (w0 * l_bw_nh * 1e-9 / 40.0) if l_bw_nh > 0 else 1e-3
    r_ext = (w0 * l_ext_nh * 1e-9 / 35.0) if l_ext_nh > 0 else 1e-3

    # 8-phase ideal LO at 785.664 MHz (2x = 1571.328 MHz -> IF = +4.092 MHz)
    tper = 1.0 / 785.664e6
    lo_lines = []
    for k in range(8):
        td = k * tper / 8.0
        lo_lines.append(f"VP{k} p{k} 0 pulse(0 {vdd} {td:.6e} 30p 30p {(tper/2-30e-12):.6e} {tper:.6e})")

    ext_net = []
    node = "rf_ac"
    if c_ext_pf > 0:
        ext_net.append(f"CEXT {node} 0 {c_ext_pf}p")
    if l_ext_nh > 0:
        ext_net.append(f"LEXT {node} rf_ext_m {l_ext_nh}n")
        ext_net.append(f"REXT rf_ext_m rf_pcb {r_ext:.4f}")
        node = "rf_pcb"
    ext_net.append(f"LBW {node} rf_bw_m {l_bw_nh}n")
    ext_net.append(f"RBW rf_bw_m rf_pad {r_bw:.4f}")

    # Available source emf = 2 mVpk -> matched 50 ohm input = 1 mVpk
    sp = f"""* RFIN pad + strap + bondwire + 5-block RF FE PEX transient CG
{inc}
{lna_t}
{gm_t}
{mix_t}
{tia_t}
VDD vdd 0 {vdd}
VVCM vcm 0 1.15
IB1 vdd ilna 50u
IB2 vdd igm 50u
IB3 vdd itiai 50u
IB4 vdd itiaq 50u
VRF rfsrc 0 sin(0 2m 1575.42e6)
RS rfsrc rf_ac0 50
CAC rf_ac0 rf_ac 100p
{chr(10).join(ext_net)}
CPAD_M rf_pad 0 329.3f
D_ESD_N 0 rf_pad diode_nd2ps_06v0 m=4 area=150p pj=106u
D_ESD_P rf_pad vdd diode_pd2nw_06v0 m=4 area=150p pj=106u
CSTRAP1 rf_pad 0 75f
RSTRAP rf_pad rfin_pin 1.37
CSTRAP2 rfin_pin 0 75f
RM5 rfin_pin rfin_mac 0.30
CM5 rfin_mac 0 15f
{chr(10).join(lo_lines)}
{inst_pex('LNA', 'lna_nc_r5', pm_lna, lna_p)}
{inst_pex('GM', 'rf_gm', pm_gm, gm_p)}
{inst_pex('MIX', 'pmix_iq', pm_mix, mix_p)}
{inst_pex('TIAI', 'tia_if', pm_ti, tia_p)}
{inst_pex('TIAQ', 'tia_if', pm_tq, tia_p)}
.options rshunt=1e12 reltol=3e-3
.control
set num_threads=2
tran 100p 560n 72n
wrdata /tmp/rf_pad_tran.dat v(ti_p)-v(ti_n) v(tq_p)-v(tq_n)
quit
.endc
.end
"""
    with tempfile.NamedTemporaryFile("w", suffix=".cir", delete=False) as f:
        f.write(sp)
        fn = f.name
    try:
        subprocess.check_output([NG, "-b", fn], stderr=subprocess.STDOUT, text=True)
    finally:
        os.unlink(fn)
    import numpy as np
    d = np.loadtxt("/tmp/rf_pad_tran.dat")
    t, vi, vq = d[:, 0], d[:, 1], d[:, 3]
    # 2 full IF periods (1/4.092 MHz = 244.38 ns -> 488.76 ns)
    tif = 2.0 / 4.092e6
    m = t >= (t[-1] - tif)
    tt, i1, q1 = t[m], vi[m] - np.mean(vi[m]), vq[m] - np.mean(vq[m])
    w = 2 * math.pi * 4.092e6
    ci = 2 * np.trapezoid(i1 * np.exp(-1j * w * tt), tt) / (tt[-1] - tt[0])
    cq = 2 * np.trapezoid(q1 * np.exp(-1j * w * tt), tt) / (tt[-1] - tt[0])
    # CG relative to available matched input (1 mVpk = Vemf/2)
    cg_db = 20 * math.log10(0.5 * (abs(ci) + abs(cq)) / 1e-3)
    ph = (math.degrees(math.atan2(cq.imag, cq.real) - math.atan2(ci.imag, ci.real)) + 180) % 360 - 180
    # Complex image rejection (I + jQ)
    cpos = ci + 1j * cq
    cneg = ci - 1j * cq
    irr = 20 * math.log10(abs(cpos) / max(abs(cneg), 1e-12))
    return cg_db, ph, irr


if __name__ == "__main__":
    print("=== 1. Baseline (No Pad/Strap/BW) vs Pad + 8xM2 Strap + Bondwire Sweep (TT) ===")
    r0 = run_ac_case("tt", 0.0, with_pad=False)
    print(f"  Macro-pin only (no pad/BW): S11={r0['s11_f0']:+6.2f} dB | Zin={r0['re_f0']:5.1f}{r0['im_f0']:+6.1f}j | LNA_G(sys)={r0['vg_sys_f0']:+5.2f} dB")
    for lbw in (0.0, 1.0, 1.5, 2.0, 2.5, 3.0):
        r = run_ac_case("tt", lbw, with_pad=True)
        print(f"  Pad+Strap + Lbw={lbw:3.1f} nH : S11={r['s11_f0']:+6.2f} dB (min {r['s11_min']:+5.1f} @ {r['f_s11_min']/1e9:.2f} GHz) | "
              f"Zin={r['re_f0']:5.1f}{r['im_f0']:+6.1f}j | LNA_G(sys)={r['vg_sys_f0']:+5.2f} dB")

    print("\n=== 2. PCB 2-Element L-Match Optimization (Shunt C_ext at 50-ohm port + Series L_ext to Lbw=1.5 nH) ===")
    # Analytically: Zin = 24.5 - j11.8 ohm -> Q_match = sqrt(50/24.5 - 1) = 1.020
    # X_series_needed = +11.8 + 1.020*24.5 = +36.8 ohm -> L_ext = 3.72 nH (standard 3.6 or 3.9 nH)
    # B_shunt_needed = Q_match / 50 = 0.0204 S -> C_ext = 2.06 pF (standard 2.0 or 2.2 pF)
    best2 = None
    for lext in (3.0, 3.3, 3.6, 3.9, 4.3):
        for cext in (1.5, 1.8, 2.0, 2.2, 2.4):
            r = run_ac_case("tt", 1.5, c_ext_pf=cext, l_ext_nh=lext, with_pad=True)
            if best2 is None or r["s11_f0"] < best2[0]:
                best2 = (r["s11_f0"], lext, cext, r)
    _, l_opt, c_opt, r_opt = best2
    print(f"  Optimal E24 2-element PCB L-match (Lbw=1.5 nH): shunt C_ext={c_opt:.1f} pF + series L_ext={l_opt:.1f} nH")
    print(f"    -> TT S11={r_opt['s11_f0']:+.2f} dB, Zin={r_opt['re_f0']:.1f}{r_opt['im_f0']:+.1f}j, LNA_G(sys)={r_opt['vg_sys_f0']:+.2f} dB")
    for c in ("tt", "ss", "ff"):
        r_raw = run_ac_case(c, 1.5, c_ext_pf=0.0, l_ext_nh=0.0, with_pad=True)
        r_m = run_ac_case(c, 1.5, c_ext_pf=c_opt, l_ext_nh=l_opt, with_pad=True)
        print(f"  {c.upper()} (raw  Lbw=1.5nH)           : S11={r_raw['s11_f0']:+6.2f} dB | Zin={r_raw['re_f0']:5.1f}{r_raw['im_f0']:+6.1f}j | LNA_G(sys)={r_raw['vg_sys_f0']:+5.2f} dB")
        print(f"  {c.upper()} (L-match C={c_opt:.1f}p, L={l_opt:.1f}n): S11={r_m['s11_f0']:+6.2f} dB | Zin={r_m['re_f0']:5.1f}{r_m['im_f0']:+6.1f}j | LNA_G(sys)={r_m['vg_sys_f0']:+5.2f} dB")

    print("\n=== 3. Full 5-Block RF FE Transient PEX CG (Pad+Strap+Lbw=1.5 nH, raw vs 2-elem L-match) ===")
    for tag, cext, lext in (
        ("raw (Lbw=1.5 nH)", 0.0, 0.0),
        (f"L-match (C={c_opt:.1f}pF, L={l_opt:.1f}nH)", c_opt, l_opt),
    ):
        cg, ph, irr = run_tran_cg("tt", 1.5, c_ext_pf=cext, l_ext_nh=lext)
        print(f"  TT {tag:34s}: CG(+4.092M)={cg:+5.2f} dB | ph(Q-I)={ph:+6.2f} deg | IQ_IRR={irr:4.1f} dB")
