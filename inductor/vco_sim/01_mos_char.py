#!/usr/bin/env python3
"""GF180MCU 3.3V CMOS RF Device Characterization (nfet_03v3, pfet_03v3, cap_nmos_03v3)
aligned with CMOS Analog/RF IC Design Textbook guidelines (Veff, gm/Id, fT, Wp/Wn ratio,
long-L tail current source ro*gm, and AMOS varactor C-V tuning range).
"""
import json
import math
import os
import re
import subprocess
import tempfile

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PDK_DIR = "/home/noritsuna/pdk/gf180mcuD/libs.tech/ngspice"


def run_ngspice(netlist: str) -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".sp", delete=False) as f:
        f.write(netlist)
        path = f.name
    try:
        r = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True, check=True)
        return r.stdout
    finally:
        os.unlink(path)


def char_mos(device: str, L_um: float, W_um: float, nf: int, vds_abs: float, is_pmos: bool, corner: str = "typical"):
    """Sweep |Vgs| and extract Vth, Veff, Id, gm, gm/Id, gds, gm*ro, Cgg, fT."""
    vgs_list = [0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20, 1.40]
    wf = W_um / nf
    # Realistic shared S/D diffusion parasitics (GF180MCU 3.3V: S/D contact strip ~0.60 um)
    as_val = wf * 0.60 * ((nf // 2) + 1)
    ad_val = wf * 0.60 * ((nf + 1) // 2)
    ps_val = 2.0 * (wf + 0.60) * ((nf // 2) + 1)
    pd_val = 2.0 * (wf + 0.60) * ((nf + 1) // 2)

    if not is_pmos:
        bias = f"""Vd d 0 {vds_abs}
Vg g 0 {{vgs}}
XM1 d g 0 0 {device} W={W_um}u L={L_um}u nf={nf} ad={ad_val:.3f}p as={as_val:.3f}p pd={pd_val:.3f}u ps={ps_val:.3f}u"""
        id_expr = "-i(Vd)"
    else:
        bias = f"""Vs s 0 3.3
Vd d 0 {{3.3 - {vds_abs}}}
Vg g 0 {{3.3 - vgs}}
XM1 d g s s {device} W={W_um}u L={L_um}u nf={nf} ad={ad_val:.3f}p as={as_val:.3f}p pd={pd_val:.3f}u ps={ps_val:.3f}u"""
        id_expr = "i(Vd)"

    net = f"""* GF180MCU {device} L={L_um}u W={W_um}u nf={nf} ({corner})
.include {PDK_DIR}/design.ngspice
.lib {PDK_DIR}/sm141064.ngspice {corner}
.param vgs=0.9
{bias}
.control
set noaskquit
foreach v {' '.join(f'{x:.2f}' for x in vgs_list)}
  alterparam vgs=$v
  reset
  op
  let id_val = {id_expr}
  let vth_val = @m.xm1.m0[vth]
  let gm_val = @m.xm1.m0[gm]
  let gds_val = @m.xm1.m0[gds]
  let cgg_val = abs(@m.xm1.m0[cgg])
  let cdd_val = abs(@m.xm1.m0[cdd])
  echo "ROW $v $&id_val $&vth_val $&gm_val $&gds_val $&cgg_val $&cdd_val"
end
.endc
.end
"""
    out = run_ngspice(net)
    rows = []
    for line in out.splitlines():
        m = re.match(r"ROW\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)", line.strip())
        if m:
            vgs, id_a, vth, gm, gds, cgg, cdd = [float(x) for x in m.groups()]
            veff = vgs - abs(vth)
            gm_id = gm / max(id_a, 1e-12)
            gm_ro = gm / max(gds, 1e-12)
            ft_ghz = gm / (2.0 * math.pi * max(cgg, 1e-18)) / 1e9
            rows.append({
                "Vgs_V": round(vgs, 2),
                "Vth_V": round(abs(vth), 3),
                "Veff_V": round(veff, 3),
                "Id_mA": round(id_a * 1e3, 3),
                "Id_per_W_uA_um": round(id_a * 1e6 / W_um, 2),
                "gm_mS": round(gm * 1e3, 3),
                "gm_per_W_uS_um": round(gm * 1e6 / W_um, 1),
                "gm_over_Id_1_V": round(gm_id, 2),
                "ro_ohm": round(1.0 / max(gds, 1e-12), 1),
                "gm_ro": round(gm_ro, 1),
                "Cgg_fF": round(cgg * 1e15, 2),
                "Cgg_per_W_fF_um": round(cgg * 1e15 / W_um, 3),
                "Cdd_fF": round(cdd * 1e15, 2),
                "fT_GHz": round(ft_ghz, 2),
            })
    return rows


def char_amos_varactor(L_um: float = 0.5, W_um: float = 5.0, n_par: int = 8, f_ghz: float = 3.143, corner: str = "typical"):
    """Extract C(Vtune) and Q(Vtune) of GF180MCU cap_nmos_03v3 AMOS varactor at f_ghz."""
    vt_list = [0.0, 0.4, 0.8, 1.2, 1.5, 1.65, 1.8, 2.0, 2.4, 2.8, 3.3]
    # Gate biased at Vcm = 1.65V (Complementary CMOS VCO tank DC), bulk/S/D swept by Vtune
    insts = "\n".join(f"XVAR{i} g vt cap_nmos_03v3 c_length={L_um}u c_width={W_um}u" for i in range(n_par))
    net = f"""* GF180MCU cap_nmos_03v3 AMOS Varactor C-V at {f_ghz} GHz ({corner})
.include {PDK_DIR}/design.ngspice
.lib {PDK_DIR}/sm141064.ngspice {corner}
.lib {PDK_DIR}/sm141064.ngspice moscap_{corner}
.param vt_dc=1.65
Vg g 0 DC 1.65 AC 1
Vtune vt 0 DC {{vt_dc}}
{insts}
.control
set noaskquit
foreach vt {' '.join(f'{x:.2f}' for x in vt_list)}
  alterparam vt_dc=$vt
  reset
  ac lin 3 {f_ghz-0.01}g {f_ghz+0.01}g
  let y_in = -i(Vg)[1]
  let g_re = real(y_in)
  let b_im = imag(y_in)
  let c_ff = b_im / (2 * 3.14159265 * {f_ghz}e9) * 1e15
  let q_var = b_im / max(abs(g_re), 1e-12)
  echo "CV $vt $&c_ff $&q_var $&g_re"
end
.endc
.end
"""
    out = run_ngspice(net)
    rows = []
    for line in out.splitlines():
        m = re.match(r"CV\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)\s+([0-9.eE+-]+)", line.strip())
        if m:
            vt, cff, qv, gre = [float(x) for x in m.groups()]
            rows.append({
                "Vtune_V": round(vt, 2),
                "Vgb_V": round(1.65 - vt, 2),
                "C_fF": round(cff, 2),
                "Q_3p14G": round(qv, 1),
            })
    return rows


def main():
    print("=" * 96)
    print("GF180MCU 3.3V RF CMOS Device Characterization (Textbook Guidelines Check)")
    print("=" * 96)

    n_core = char_mos("nfet_03v3", L_um=0.28, W_um=40.0, nf=8, vds_abs=1.5, is_pmos=False)
    p_core = char_mos("pfet_03v3", L_um=0.28, W_um=100.0, nf=20, vds_abs=1.5, is_pmos=True)
    n_tail = char_mos("nfet_03v3", L_um=0.80, W_um=80.0, nf=16, vds_abs=0.6, is_pmos=False)
    var_cv = char_amos_varactor(L_um=0.5, W_um=5.0, n_par=8, f_ghz=3.143)

    def print_table(title, rows):
        print(f"\n--- {title} ---")
        print(f"{'Vgs':>5} {'Vth':>5} {'Veff':>6} {'Id/W':>8} {'gm/W':>8} {'gm/Id':>6} {'gm*ro':>6} {'Cgg/W':>7} {'fT(GHz)':>8}")
        for r in rows:
            print(f"{r['Vgs_V']:5.2f} {r['Vth_V']:5.3f} {r['Veff_V']:6.3f} "
                  f"{r['Id_per_W_uA_um']:8.1f} {r['gm_per_W_uS_um']:8.1f} {r['gm_over_Id_1_V']:6.2f} "
                  f"{r['gm_ro']:6.1f} {r['Cgg_per_W_fF_um']:7.3f} {r['fT_GHz']:8.2f}")

    print_table("nfet_03v3 (L=0.28u min-L RF core, Wf=5u, Vds=1.5V, TT)", n_core)
    print_table("pfet_03v3 (L=0.28u min-L RF core, Wf=5u, |Vds|=1.5V, TT)", p_core)
    print_table("nfet_03v3 (L=0.80u long-L tail current source, Wf=5u, Vds=0.6V, TT)", n_tail)

    # Interpolate Wp/Wn ratio at Veff = 0.20 V (textbook sweet spot: Veff = 0.15..0.20 V)
    def interp_veff(rows, target_veff=0.20):
        for i in range(len(rows) - 1):
            if rows[i]["Veff_V"] <= target_veff <= rows[i + 1]["Veff_V"]:
                t = (target_veff - rows[i]["Veff_V"]) / max(rows[i + 1]["Veff_V"] - rows[i]["Veff_V"], 1e-6)
                return {k: rows[i][k] + t * (rows[i + 1][k] - rows[i][k])
                        for k in ("Id_per_W_uA_um", "gm_per_W_uS_um", "gm_over_Id_1_V", "Cgg_per_W_fF_um", "fT_GHz")}
        return rows[2]

    n_020 = interp_veff(n_core, 0.20)
    p_020 = interp_veff(p_core, 0.20)
    wp_wn_id = n_020["Id_per_W_uA_um"] / p_020["Id_per_W_uA_um"]
    wp_wn_gm = n_020["gm_per_W_uS_um"] / p_020["gm_per_W_uS_um"]

    print("\n--- Textbook Optimal Bias Point Comparison (Veff = 0.20 V, L = 0.28 um) ---")
    print(f"  nfet_03v3 : Id/W = {n_020['Id_per_W_uA_um']:.1f} uA/um | gm/W = {n_020['gm_per_W_uS_um']:.1f} uS/um | gm/Id = {n_020['gm_over_Id_1_V']:.1f} V^-1 | Cgg/W = {n_020['Cgg_per_W_fF_um']:.2f} fF/um | fT = {n_020['fT_GHz']:.1f} GHz")
    print(f"  pfet_03v3 : Id/W = {p_020['Id_per_W_uA_um']:.1f} uA/um | gm/W = {p_020['gm_per_W_uS_um']:.1f} uS/um | gm/Id = {p_020['gm_over_Id_1_V']:.1f} V^-1 | Cgg/W = {p_020['Cgg_per_W_fF_um']:.2f} fF/um | fT = {p_020['fT_GHz']:.1f} GHz")
    print(f"  => GF180MCU 3.3V Optimal Wp/Wn for equal gm  : {wp_wn_gm:.2f}x  (textbook guideline: 2.0..3.0x)")
    print(f"  => GF180MCU 3.3V Optimal Wp/Wn for equal Id  : {wp_wn_id:.2f}x")
    print(f"  => Combined parasitic Cgg per mS of Gm_tank  : "
          f"NMOS-only = {2*n_020['Cgg_per_W_fF_um']/(n_020['gm_per_W_uS_um']/1000):.1f} fF/mS | "
          f"Comp CMOS (Wp/Wn={wp_wn_gm:.1f}) = "
          f"{(n_020['Cgg_per_W_fF_um'] + wp_wn_gm*p_020['Cgg_per_W_fF_um'])/(0.5*(n_020['gm_per_W_uS_um']+wp_wn_gm*p_020['gm_per_W_uS_um'])/1000):.1f} fF/mS")

    print("\n--- cap_nmos_03v3 AMOS Varactor C-V (8 x [W=5u, L=0.5u], Vcm=1.65V, f=3.143 GHz) ---")
    c_min = min(r["C_fF"] for r in var_cv)
    c_max = max(r["C_fF"] for r in var_cv)
    for r in var_cv:
        print(f"  Vtune={r['Vtune_V']:4.2f} V (Vgb={r['Vgb_V']:+5.2f} V) : C = {r['C_fF']:6.2f} fF | Q = {r['Q_3p14G']:6.1f}")
    print(f"  => Cmax/Cmin = {c_max/max(c_min,1e-6):.2f}x  (Cmin={c_min:.1f} fF, Cmax={c_max:.1f} fF, dC={c_max-c_min:.1f} fF)")

    summary = {
        "nfet_03v3_L0p28": n_core,
        "pfet_03v3_L0p28": p_core,
        "nfet_03v3_tail_L0p80": n_tail,
        "at_Veff_0p20V": {
            "nfet": {k: round(v, 3) for k, v in n_020.items()},
            "pfet": {k: round(v, 3) for k, v in p_020.items()},
            "Wp_over_Wn_equal_gm": round(wp_wn_gm, 2),
            "Wp_over_Wn_equal_Id": round(wp_wn_id, 2),
        },
        "amos_varactor_8x_5u_0p5u": {
            "rows": var_cv,
            "Cmin_fF": round(c_min, 2),
            "Cmax_fF": round(c_max, 2),
            "ratio": round(c_max / max(c_min, 1e-6), 2),
        },
    }
    out_json = os.path.join(OUT_DIR, "mos_char_results.json")
    with open(out_json, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\n[OK] Saved {out_json}")


if __name__ == "__main__":
    main()
