#!/usr/bin/env python3
"""End-to-End Full-Chain Linked RC-PEX Transient Verification for GNSS AFE rev.5b (PDK 18519922).
Runs:
  Part A: verify_sys_linked_pex (VCO Band-1/2, Closed-loop PLL PEX cold start, 6-block RF FE PEX with VCM=0.80V)
  Part B: Complete 10-block Full-Chain RC-PEX + rev.5b top_wires.json parasitics:
          bgr_bias + vco_maneatis4 + lna_nc_r5 + rf_gm + pmix_iq + 2x tia_if + if_complex_r5 + 2x adc2b_r5
          (Cases: tt27_rf_sig, ttm40_no_rf, ss85_rf_sig)
"""
import os, sys, re, json, time, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np

ROOT = "/home/noritsuna/GPS/rev5_hybrid_r5b"
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import run_r5
from verify_pex_blocks import load_pex, inst_pex

MAG = os.path.join(ROOT, "layout", "mag")
OUT = os.path.join(ROOT, "sim", "e2e_r5b")
os.makedirs(OUT, exist_ok=True)
PDK = os.path.expanduser("~/pdk/gf180mcuD/libs.tech/ngspice")

def inc_models(mos, pas, temp):
    return "\n".join([
        f".include {PDK}/design.ngspice",
        f".lib {PDK}/sm141064.ngspice {mos}",
        f".lib {PDK}/sm141064.ngspice bjt_{pas}",
        f".lib {PDK}/sm141064.ngspice diode_{pas}",
        f".lib {PDK}/sm141064.ngspice res_{pas}",
        f".lib {PDK}/sm141064.ngspice mimcap_{pas}",
        f".temp {temp}",
    ])

def top_wire_parasitics(nets_keep):
    """Emit ground C and inter-net coupling C from rev.5b top_wires.json for selected signal/bias nets."""
    tw = json.load(open(os.path.join(MAG, "top_wires.json")))
    lines = ["* rev.5b top_wires.json signal & bias parasitics"]
    ci = 0
    seen_pairs = set()
    for n in sorted(nets_keep):
        if n not in tw:
            continue
        c_g = tw[n].get("c", 0.0)
        if c_g > 1e-16:
            ci += 1
            lines.append(f"CTWG_{ci} {n} 0 {c_g:.4e}")
        for nb, cc in tw[n].get("cc", {}).items():
            if nb in nets_keep and cc > 1e-16:
                pair = tuple(sorted((n, nb)))
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    ci += 1
                    lines.append(f"CTWC_{ci} {pair[0]} {pair[1]} {cc:.4e}")
    return "\n".join(lines), ci

def build_full_chain_deck(tag, mos, pas, temp, vdd, band, vbp_v, vtn_v, rf_amp_v):
    bgr_t, bgr_p = load_pex("bgr_bias")
    vco_t, vco_p = load_pex("vco_maneatis4")
    lna_t, lna_p = load_pex("lna_nc_r5")
    gm_t,  gm_p  = load_pex("rf_gm")
    mix_t, mix_p = load_pex("pmix_iq")
    tia_t, tia_p = load_pex("tia_if")
    ifc_t, ifc_p = load_pex("if_complex_r5")
    adc_t, adc_p = load_pex("adc2b_r5")

    keep = {
        "lna_p", "lna_n", "gm_p", "gm_n",
        "mix_ip", "mix_in", "mix_qp", "mix_qn",
        "tia_ip", "tia_in", "tia_qp", "tia_qn",
        "aip", "ain", "aqp", "aqn",
        "vcm_bg", "vtn", "i_lna", "i_gm", "i_vga", "i_vco",
        "p0", "p1", "p2", "p3", "p4", "p5", "p6", "p7",
    }
    tw_txt, tw_n = top_wire_parasitics(keep)
    dat_f = os.path.join(OUT, f"{tag}.dat")

    pm_bgr = dict(I_LNA="i_lna", I_GM="i_gm", I_TIA="i_tia_dum", I_CBPF="i_cbpf_dum",
                  I_VGA="i_vga", I_VCO="i_vco", I_CP="i_cp_dum", I_AUX="i_aux_dum",
                  VCM_BG="vcm_bg", VBG_MON="vbg_mon", VDD="vdd", VSS="0")
    pm_vco = dict(VDD="vddv", VSS="0", VBP="vbp", IREF="i_vco", B0="b0", B1="b1", CK_DIV="ck_div",
                  **{f"P{k}": f"p{k}" for k in range(8)})
    pm_lna = dict(RFIN="rfin", IREF="i_lna", OUTP="lna_p", OUTN="lna_n", VDD="vdd", VSS="0")
    pm_gm  = dict(INP="lna_p", INN="lna_n", IREF="i_gm", OUTP="gm_p", OUTN="gm_n", VDD="vdd", VSS="0")
    pm_mix = dict(RFP="gm_p", RFN="gm_n", IFIP="mix_ip", IFIN="mix_in", IFQP="mix_qp", IFQN="mix_qn",
                  VDD="vdd", VSS="0", **{f"P{k}": f"p{k}" for k in range(8)})
    pm_ti  = dict(INP="mix_ip", INN="mix_in", IREF="i_tiai", VCM="vcm_bg", OUTP="tia_ip", OUTN="tia_in", VDD="vdd", VSS="0")
    pm_tq  = dict(INP="mix_qp", INN="mix_qn", IREF="i_tiaq", VCM="vcm_bg", OUTP="tia_qp", OUTN="tia_qn", VDD="vdd", VSS="0")
    pm_ifc = dict(INIP="tia_ip", ININ="tia_in", INQP="tia_qp", INQN="tia_qn",
                  G1A="0", G1B="0", G2A="0", G2B="0", G3A="0", G3B="0",
                  IREF_VGA="i_vga", VTN="vtn",
                  OUTIP="aip", OUTIN="ain", OUTQP="aqp", OUTQN="aqn", VDD="vdd", VSS="0")
    pm_adi = dict(INP="aip", INN="ain", CLK="fs", IREF="i_ai", SIGN="i_sign", MAG="i_mag", VDD="vdd", VSS="0")
    pm_adq = dict(INP="aqp", INN="aqn", CLK="fs", IREF="i_aq", SIGN="q_sign", MAG="q_mag", VDD="vdd", VSS="0")

    rf_src = f"VRF rfsrc 0 sin(0 {rf_amp_v:.6e} 1575.42e6)" if rf_amp_v > 0 else "VRF rfsrc 0 dc 0"
    deck = f"""* Full 10-Block End-to-End Linked RC-PEX + rev.5b top_wires ({tag})
{inc_models(mos, pas, temp)}
{bgr_t}
{vco_t}
{lna_t}
{gm_t}
{mix_t}
{tia_t}
{ifc_t}
{adc_t}

VDD vdd 0 {vdd:.4f}
VDDV vddv 0 {vdd:.4f}
VVBP vbp 0 {vbp_v:.4f}
VVTN vtn 0 {vtn_v:.4f}
VB0 b0 0 {vdd if (band & 1) else 0:.4f}
VB1 b1 0 {vdd if (band & 2) else 0:.4f}
VFS fs 0 pulse(0 {vdd:.4f} 20n 0.4n 0.4n 30n 61.095n)
* Local mirrored 47uA feeds for TIA I/Q & ADC I/Q (matches top-level split mirrors)
ITIAI vdd i_tiai 47u
ITIAQ vdd i_tiaq 47u
IAI vdd i_ai 47u
IAQ vdd i_aq 47u
* Dummy loads for unused BGR outputs
VDT1 i_tia_dum 0 1.0
VDT2 i_cbpf_dum 0 1.0
VDT3 i_cp_dum 0 1.0
VDT4 i_aux_dum 0 1.0
* Mandatory 100 pF external DC-blocking cap on RFIN
{rf_src}
RS rfsrc rf_ac 50
CAC rf_ac rfin 100p
CLD ck_div 0 15f
CLIS i_sign 0 20f
CLIM i_mag  0 20f
CLQS q_sign 0 20f
CLQM q_mag  0 20f

{inst_pex('BGR',  'bgr_bias',      pm_bgr, bgr_p)}
{inst_pex('VCO',  'vco_maneatis4', pm_vco, vco_p)}
{inst_pex('LNA',  'lna_nc_r5',     pm_lna, lna_p)}
{inst_pex('GM',   'rf_gm',         pm_gm,  gm_p)}
{inst_pex('MIX',  'pmix_iq',       pm_mix, mix_p)}
{inst_pex('TIAI', 'tia_if',        pm_ti,  tia_p)}
{inst_pex('TIAQ', 'tia_if',        pm_tq,  tia_p)}
{inst_pex('IF',   'if_complex_r5', pm_ifc, ifc_p)}
{inst_pex('ADI',  'adc2b_r5',      pm_adi, adc_p)}
{inst_pex('ADQ',  'adc2b_r5',      pm_adq, adc_p)}

{tw_txt}

.options rshunt=1e12 reltol=3e-3 method=gear
.control
set num_threads=2
tran 80p 1100n 300n
meas tran tv1 when v(p0)={vdd/2:.3f} rise=1 from=950n to=1095n
meas tran tv2 when v(p0)={vdd/2:.3f} rise=21 from=950n to=1095n
meas tran vbg_end find v(vbg_mon) at=1050n
meas tran vcm_end find v(vcm_bg)  at=1050n
meas tran idda avg i(VDD) from=600n to=1090n
meas tran iddv avg i(VDDV) from=600n to=1090n
wrdata {dat_f} v(tia_ip)-v(tia_in) v(tia_qp)-v(tia_qn) v(aip)-v(ain) v(aqp)-v(aqn) v(i_sign) v(i_mag) v(q_sign) v(q_mag)
print tv1 tv2 vbg_end vcm_end idda iddv
quit
.endc
.end
"""
    return deck, dat_f, tw_n

def run_case(args):
    tag, mos, pas, temp, vdd, band, vbp_v, vtn_v, rf_amp_v = args
    t0 = time.time()
    deck, dat_f, tw_n = build_full_chain_deck(tag, mos, pas, temp, vdd, band, vbp_v, vtn_v, rf_amp_v)
    sp = os.path.join(OUT, f"{tag}.spice")
    open(sp, "w").write(deck)
    r = subprocess.run(["ngspice", "-b", sp], cwd=OUT, capture_output=True, text=True, timeout=3600)
    log = r.stdout + "\n" + r.stderr
    open(os.path.join(OUT, f"{tag}.log"), "w").write(log)
    vals = {m.group(1).lower(): float(m.group(2)) for m in re.finditer(r"^\s*([a-z0-9_]+)\s*=\s*([-+0-9.eE]+)", log, re.M)}
    dt = time.time() - t0
    return tag, vals, dat_f, dt, tw_n, rf_amp_v

def analyze(tag, vals, dat_f, dt, tw_n, rf_amp_v):
    tv1, tv2 = vals.get("tv1", 0), vals.get("tv2", 0)
    fvco = 20.0 / (tv2 - tv1) if (tv2 > tv1) else 0.0
    fif = 1575.42e6 - 2.0 * fvco
    vbg = vals.get("vbg_end", 0)
    vcm = vals.get("vcm_end", 0)
    idda = -vals.get("idda", 0) * 1e3
    iddv = -vals.get("iddv", 0) * 1e3
    print(f"\n--- [{tag}] ({dt:.1f}s, {tw_n} top-wire caps) ---", flush=True)
    print(f"  BGR: Vbg={vbg:.4f}V, Vcm={vcm:.4f}V | Supply: VDDA={idda:.1f}mA, VDDV={iddv:.1f}mA | f_VCO={fvco*1e-6:.2f}MHz (f_IF={fif*1e-6:+.2f}MHz)", flush=True)
    if not os.path.exists(dat_f) or os.path.getsize(dat_f) == 0:
        print("  ERROR: no .dat output!", flush=True)
        return
    d = np.loadtxt(dat_f)
    t = d[:, 0]
    vti, vtq = d[:, 1], d[:, 3]
    vai, vaq = d[:, 5], d[:, 7]
    isg, img, qsg, qmg = d[:, 9], d[:, 11], d[:, 13], d[:, 15]
    # Uniform resample on last 500 ns (600..1100 ns)
    t0, t1 = max(t[0], t[-1] - 500e-9), t[-1]
    N = 4096
    ts = np.linspace(t0, t1, N, endpoint=False)
    fs_s = N / (t1 - t0)
    def spec(x):
        y = np.interp(ts, t, x)
        y = y - np.mean(y)
        win = np.hanning(N)
        X = np.fft.rfft(y * win) * (2.0 / np.sum(win))
        freqs = np.fft.rfftfreq(N, 1.0 / fs_s)
        return freqs, np.abs(X), y
    freqs, mti, yti = spec(vti)
    _,     mtq, ytq = spec(vtq)
    _,     mai, yai = spec(vai)
    _,     maq, yaq = spec(vaq)
    # Peak in 10..40 MHz (RF_GM oscillation check) and 2..7 MHz (IF band)
    m_osc = (freqs >= 10e6) & (freqs <= 40e6)
    m_if  = (freqs >= 2e6)  & (freqs <= 7e6)
    pk_osc_uv = max(mti[m_osc].max(), mtq[m_osc].max()) * 1e6
    pk_if_tia_uv = max(mti[m_if].max(), mtq[m_if].max()) * 1e6
    pk_if_vga_mv = max(mai[m_if].max(), maq[m_if].max()) * 1e3
    f_pk_vga = freqs[m_if][np.argmax(mai[m_if])] * 1e-6

    # Complex DFT at actual fif
    if abs(fif) > 0.5e6 and rf_amp_v > 0:
        t_per = 1.0 / abs(fif)
        n_per = max(1, int((t1 - t0) / t_per))
        tc = np.linspace(t1 - n_per * t_per, t1, 4096, endpoint=False)
        e = np.exp(-1j * 2 * np.pi * fif * (tc - tc[0]))
        def cft(x):
            y = np.interp(tc, t, x); y -= np.mean(y)
            return 2 * np.mean(y * e), y
        cti, yt_i = cft(vti); ctq, yt_q = cft(vtq)
        cai, ya_i = cft(vai); caq, ya_q = cft(vaq)
        vin_pk = rf_amp_v / 2.0  # matched 50 ohm source -> V_in = V_src / 2
        cg_tia = 20 * np.log10(abs(cti) / vin_pk + 1e-18)
        cg_tot = 20 * np.log10(abs(cai) / vin_pk + 1e-18)
        ph_tia = np.angle(ctq / cti, deg=True)
        ph_vga = np.angle(caq / cai, deg=True)
        cpos_v = np.mean((ya_i + 1j * ya_q) * e)
        cneg_v = np.mean((ya_i + 1j * ya_q) * np.conj(e))
        irr_v  = 20 * np.log10(abs(cpos_v) / (abs(cneg_v) + 1e-18))
        print(f"  RF->TIA Gain={cg_tia:+.2f} dB (ph Q-I={ph_tia:+.1f} deg) | RF->VGA(min) Total Gain={cg_tot:+.2f} dB (ph Q-I={ph_vga:+.1f} deg, IRR={irr_v:+.1f} dB)", flush=True)
    print(f"  TIA 10..40MHz max spur={pk_osc_uv:.1f} uV | TIA 2..7MHz peak={pk_if_tia_uv:.1f} uV | VGA 2..7MHz peak={pk_if_vga_mv:.1f} mV (@{f_pk_vga:.2f} MHz)", flush=True)
    # ADC bit transitions on last 500 ns
    mask = t >= t0
    i_codes = set(zip((isg[mask] > 1.5).astype(int), (img[mask] > 1.5).astype(int)))
    q_codes = set(zip((qsg[mask] > 1.5).astype(int), (qmg[mask] > 1.5).astype(int)))
    print(f"  ADC2B PEX live outputs: I_codes={len(i_codes)}/4 {sorted(i_codes)} | Q_codes={len(q_codes)}/4 {sorted(q_codes)} | VGA_I pp={(vai[mask].max()-vai[mask].min())*1e3:.0f}mV", flush=True)

if __name__ == "__main__":
    print("=========================================================================", flush=True)
    print("PART A: verify_sys_linked_pex.py (VCO + Closed-Loop PLL + 6-block RF FE)", flush=True)
    print("=========================================================================", flush=True)
    import verify_sys_linked_pex as vsp
    band, vbp_est = vsp.test_vco_tt_points()
    vbp_lock, fvco_lock = vsp.test_closed_loop_pll(band)
    vbp_use = vbp_lock if (not np.isnan(vbp_lock) and 0.9 <= vbp_lock <= 2.3) else vbp_est
    vsp.test_real_vco_6block_rffe(band, vbp_use)

    print("\n=========================================================================", flush=True)
    print("PART B: Full 10-Block End-to-End RC-PEX + rev.5b top_wires.json (3 cases)", flush=True)
    print("=========================================================================", flush=True)
    # Calibrated VBP for TT27 (~vbp_use), TT-40 (slightly higher), SS85 Band=3 (~1.25V -> ~785MHz)
    cases = [
        ("tt27_rf_sig",  "typical", "typical",  27, 3.300, band, vbp_use,        0.96, 100e-6),  # -70 dBm RF signal (100uV src = 50uV matched -> ~3.5mV TIA -> ~220mV VGA!)
        ("ttm40_no_rf",  "typical", "typical", -40, 3.300, band, vbp_use + 0.12, 0.92, 0.0),     # ZERO RF input @ TT -40C (oscillation & top-wire spur check!)
        ("ss85_rf_sig",  "ss",      "ss",       85, 3.135, 3,    1.25,           1.14, 200e-6),  # SS 85C 3.135V RF signal
    ]
    with ThreadPoolExecutor(max_workers=3) as ex:
        for res in ex.map(run_case, cases):
            analyze(*res)
    print("\n=== ALL END-TO-END LINKED RC-PEX SIMULATIONS COMPLETE ===", flush=True)
