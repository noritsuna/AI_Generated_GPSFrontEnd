"""Final system-level linked full RC PEX verification (Magic 8.3.709 + GF180MCU PDK 2fdf40d5):
1. vco_maneatis4 TT Band-1/2 operating point, duty cycle, 8-phase error, and supply pushing.
2. Closed-loop PLL full RC PEX (refbuf_r5 + pll_core_r5 + vco_maneatis4) cold start from VBP=3.30 V.
3. Real-VCO-driven 6-block RF FE full RC PEX (vco_maneatis4 + lna_nc_r5 + rf_gm + pmix_iq + 2x tia_if).
"""
import os, sys, numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import run_r5, verify_stage1a as va
from verify_pex_blocks import load_pex, inst_pex


def test_vco_tt_points():
    print("=== 1. Magic 8.3.709 PEX vco_maneatis4 TT Band-1/2 & Pushing ===")
    vco_txt, vco_ports = load_pex("vco_maneatis4")
    inc, vdd = run_r5.model_inc("tt")
    results = {}
    cases = [
        ("b1_140", 1, 1.40, 0.00),
        ("b1_160", 1, 1.60, 0.00),
        ("b1_150", 1, 1.50, 0.00),
        ("b1_push", 1, 1.55, 0.05),
        ("b2_165", 2, 1.65, 0.00),
    ]
    for tag, band, vbp, dvdd in cases:
        vdd_c = vdd + dvdd
        pm = dict(VBP="vbp", IREF="iref", B0="b0", B1="b1", CK_DIV="ck_div", VDD="vdd", VSS="vss",
                  **{f"P{k}": f"p{k}" for k in range(8)})
        loads = "\n".join(f"CL{k} p{k} 0 15f" for k in range(8))
        deck = f"""* Magic 8.3.709 PEX VCO {tag}
{inc}
{vco_txt}
VDD vdd 0 {vdd_c:.4f}
VSS vss 0 0
VVBP vbp 0 {vbp:.4f}
IB vdd iref 50u
VB0 b0 0 {vdd_c if (band & 1) else 0:.4f}
VB1 b1 0 {vdd_c if (band & 2) else 0:.4f}
{loads}
CLD ck_div 0 15f
{inst_pex('VCO', 'vco_maneatis4', pm, vco_ports)}
.control
set num_threads=4
tran 15p 55n uic
meas tran t1 when v(p0)={vdd_c/2:.3f} rise=1 from=38n to=54n
meas tran t2 when v(p0)={vdd_c/2:.3f} rise=6 from=38n to=54n
meas tran tf1 when v(p0)={vdd_c/2:.3f} fall=1 from=t1 to=54n
meas tran tp1 when v(p1)={vdd_c/2:.3f} rise=1 from=t1 to=54n
meas tran tp2 when v(p2)={vdd_c/2:.3f} rise=1 from=t1 to=54n
meas tran tp4 when v(p4)={vdd_c/2:.3f} rise=1 from=t1 to=54n
meas tran idd avg i(VDD) from=40n to=54n
quit
.endc
.end
"""
        log = run_r5.ngspice(deck, f"sys_vco_{tag}")
        t1, t2, tf1 = va._g(log, "t1"), va._g(log, "t2"), va._g(log, "tf1")
        per = (t2 - t1) / 5.0
        fvco = 1e-6 / per
        duty = (tf1 - t1) / per * 100.0
        ph_err = max(abs((va._g(log, "tp1") - t1) / per * 360 - 45),
                     abs((va._g(log, "tp2") - t1) / per * 360 - 90),
                     abs((va._g(log, "tp4") - t1) / per * 360 - 180))
        idd = -va._g(log, "idd") * 1e3
        results[tag] = (band, vbp, fvco, duty, ph_err, idd)
        extra = ""
        if tag == "b1_push":
            extra = f" | pushing={(fvco - results['b1_150'][2]) / 0.05:+.1f} MHz/V"
        print(f"  {tag:8s} (B={band}, VBP={vbp:.2f}V): fVCO={fvco:6.2f} MHz | duty={duty:.1f}% | max|ph_err|={ph_err:.2f} deg | Idd={idd:.2f} mA{extra}", flush=True)
    # Pick band where 785.664 MHz sits closest to VBP=1.50 V
    f140 = results["b1_140"][2]
    f160 = results["b1_160"][2]
    vbp_785 = 1.40 + (785.664 - f140) / (f160 - f140) * 0.20
    best_band = 1 if 1.05 <= vbp_785 <= 1.95 else 2
    print(f"  -> Estimated TT 785.664 MHz on B=1 at VBP={vbp_785:.3f} V -> using Band={best_band} for closed-loop PLL", flush=True)
    return best_band, vbp_785


def test_closed_loop_pll(band):
    print(f"\n=== 2. Closed-Loop PLL Full RC PEX (Magic 8.3.709: refbuf_r5 + pll_core_r5 + vco_maneatis4, B={band}) ===", flush=True)
    rb_t, rb_p = load_pex("refbuf_r5")
    pll_t, pll_p = load_pex("pll_core_r5")
    vco_t, vco_p = load_pex("vco_maneatis4")
    inc, vdd = run_r5.model_inc("tt")

    pm_rb = dict(VDD="vddv", VSS="vss", IN="ref_in", IREF="irb", OUT="refck")
    pm_pll = dict(VDD="vdd", VDDV="vddv", VSS="vss", REFCK="refck", LO_CK="ck_div",
                  IREF="icp", ICP2="icp2", VBP="vbp", FS="fs", FB="fb", REFCK_O="refck_o")
    pm_vco = dict(VDD="vddv", VSS="vss", VBP="vbp", IREF="ivco", B0="b0", B1="b1", CK_DIV="ck_div",
                  **{f"P{k}": f"p{k}" for k in range(8)})
    loads = "\n".join(f"CL{k} p{k} 0 15f" for k in range(8))

    deck = f"""* Closed-loop PLL Full RC PEX (Magic 8.3.709)
{inc}
{rb_t}
{pll_t}
{vco_t}
VDD vdd 0 {vdd}
VDDV vddv 0 {vdd}
VSS vss 0 0
VREF ref_src 0 sin(0 0.4 16.368e6)
CREF ref_src ref_in 1n
IB_RB vddv irb 50u
IB_CP vdd icp 50u
IB_VCO vddv ivco 50u
VICP2 icp2 0 0
VB0 b0 0 {vdd if (band & 1) else 0}
VB1 b1 0 {vdd if (band & 2) else 0}
{loads}
CLFS fs 0 20f
{inst_pex('RB', 'refbuf_r5', pm_rb, rb_p)}
{inst_pex('PLL', 'pll_core_r5', pm_pll, pll_p)}
{inst_pex('VCO', 'vco_maneatis4', pm_vco, vco_p)}
.ic v(vbp)={vdd} v(ref_in)={vdd/2:.3f}
.options reltol=3e-3 rshunt=1e12
.control
set num_threads=4
tran 60p 5u uic
meas tran vbp_1u find v(vbp) at=1u
meas tran vbp_2u find v(vbp) at=2u
meas tran vbp_3u find v(vbp) at=3u
meas tran vbp_4u find v(vbp) at=4u
meas tran vbp_5u find v(vbp) at=4.95u
meas tran tv1 when v(p0)={vdd/2:.3f} rise=1 from=4.6u to=4.99u
meas tran tv2 when v(p0)={vdd/2:.3f} rise=21 from=4.6u to=4.99u
meas tran tf1 when v(fs)={vdd/2:.3f} rise=1 from=4.3u to=4.99u
meas tran tf2 when v(fs)={vdd/2:.3f} rise=6 from=4.3u to=4.99u
quit
.endc
.end
"""
    log = run_r5.ngspice(deck, "sys_pll_closed_pex")
    g = lambda k: va._g(log, k)
    fvco = 20.0 / (g("tv2") - g("tv1")) * 1e-6
    ffs = 5.0 / (g("tf2") - g("tf1")) * 1e-6
    vbp_lock = g("vbp_5u")
    print(f"  VBP cold-start trajectory (from 3.30V): 1u={g('vbp_1u'):.3f} -> 2u={g('vbp_2u'):.3f} -> 3u={g('vbp_3u'):.3f} -> 4u={g('vbp_4u'):.3f} -> 5u={vbp_lock:.3f} V", flush=True)
    print(f"  Locked @4.6-5.0 us: f_VCO = {fvco:.2f} MHz (target 785.66 MHz, err {(fvco-785.664)/785.664*100:+.2f}%) | f_FS = {ffs:.3f} MHz (target 16.368 MHz)", flush=True)
    return vbp_lock, fvco


def test_real_vco_6block_rffe(band, vbp_lock):
    print(f"\n=== 3. Real-VCO-Driven 6-Block RF FE Full RC PEX (Magic 8.3.709: vco + lna + rf_gm + pmix + 2x tia_if, B={band}, VBP={vbp_lock:.3f}V) ===", flush=True)
    vco_t, vco_p = load_pex("vco_maneatis4")
    lna_t, lna_p = load_pex("lna_nc_r5")
    gm_t, gm_p = load_pex("rf_gm")
    mix_t, mix_p = load_pex("pmix_iq")
    tia_t, tia_p = load_pex("tia_if")
    inc, vdd = run_r5.model_inc("tt")

    pm_vco = dict(VDD="vddv", VSS="vss", VBP="vbp", IREF="ivco", B0="b0", B1="b1", CK_DIV="ck_div",
                  **{f"P{k}": f"p{k}" for k in range(8)})
    pm_lna = dict(RFIN="rfin", IREF="ilna", OUTP="lna_p", OUTN="lna_n", VDD="vdd", VSS="vss")
    pm_gm  = dict(INP="lna_p", INN="lna_n", IREF="igm", OUTP="gm_p", OUTN="gm_n", VDD="vdd", VSS="vss")
    pm_mix = dict(RFP="gm_p", RFN="gm_n", IFIP="mip", IFIN="min", IFQP="mqp", IFQN="mqn", VDD="vdd", VSS="vss",
                  **{f"P{k}": f"p{k}" for k in range(8)})
    pm_ti  = dict(INP="mip", INN="min", IREF="itiai", VCM="vcm", OUTP="ip", OUTN="in", VDD="vdd", VSS="vss")
    pm_tq  = dict(INP="mqp", INN="mqn", IREF="itiaq", VCM="vcm", OUTP="qp", OUTN="qn", VDD="vdd", VSS="vss")

    dat_f = os.path.join(run_r5.SIM, "sys_6blk_rffe.dat")
    deck = f"""* Real-VCO-driven 6-block RF FE Full RC PEX (Magic 8.3.709)
{inc}
{vco_t}
{lna_t}
{gm_t}
{mix_t}
{tia_t}
VDD vdd 0 {vdd}
VDDV vddv 0 {vdd}
VSS vss 0 0
VVCM vcm 0 1.15
VVBP vbp 0 {vbp_lock:.4f}
VB0 b0 0 {vdd if (band & 1) else 0}
VB1 b1 0 {vdd if (band & 2) else 0}
IB_VCO vddv ivco 50u
IB1 vdd ilna 50u
IB2 vdd igm 50u
IB3 vdd itiai 50u
IB4 vdd itiaq 50u
CLD ck_div 0 15f
VRF rfsrc 0 sin(0 2m 1575.42e6)
RS rfsrc rf_ac 50
CAC rf_ac rfin 100p
{inst_pex('VCO', 'vco_maneatis4', pm_vco, vco_p)}
{inst_pex('LNA', 'lna_nc_r5', pm_lna, lna_p)}
{inst_pex('GM', 'rf_gm', pm_gm, gm_p)}
{inst_pex('MIX', 'pmix_iq', pm_mix, mix_p)}
{inst_pex('TIAI', 'tia_if', pm_ti, tia_p)}
{inst_pex('TIAQ', 'tia_if', pm_tq, tia_p)}
.options rshunt=1e12 reltol=3e-3
.control
set num_threads=4
tran 50p 600n 250n uic
meas tran tv1 when v(p0)={vdd/2:.3f} rise=1 from=500n to=595n
meas tran tv2 when v(p0)={vdd/2:.3f} rise=21 from=500n to=595n
meas tran tpf when v(p0)={vdd/2:.3f} fall=1 from=tv1 to=595n
wrdata {dat_f} v(ip)-v(in) v(qp)-v(qn)
quit
.endc
.end
"""
    log = run_r5.ngspice(deck, "sys_6blk_rffe_pex")
    tv1, tv2, tpf = va._g(log, "tv1"), va._g(log, "tv2"), va._g(log, "tpf")
    per = (tv2 - tv1) / 20.0
    fvco = 1.0 / per
    duty = (tpf - tv1) / per * 100.0
    fif = 1575.42e6 - 2.0 * fvco
    print(f"  Loaded real VCO (driving pmix_iq): f_VCO = {fvco*1e-6:.2f} MHz | 2*f_VCO = {2*fvco*1e-6:.2f} MHz | duty = {duty:.1f}% | f_IF = {fif*1e-6:+.3f} MHz", flush=True)

    dat = np.loadtxt(dat_f)
    t, vi, vq = dat[:, 0], dat[:, 1], dat[:, 3]
    # Use 1 exact IF period (abs(fif)) at end of simulation
    t_per = 1.0 / abs(fif)
    t_end = t[-1]
    t_start = max(t[0], t_end - t_per)
    ts = np.linspace(t_start, t_end, 4096, endpoint=False)
    vis = np.interp(ts, t, vi); vqs = np.interp(ts, t, vq)
    vis -= np.mean(vis); vqs -= np.mean(vqs)
    e_pos = np.exp(-1j * 2 * np.pi * fif * (ts - t_start))
    ci = 2 * np.mean(vis * e_pos)
    cq = 2 * np.mean(vqs * e_pos)
    c_pos = np.mean((vis + 1j * vqs) * e_pos)
    c_neg = np.mean((vis + 1j * vqs) * np.conj(e_pos))
    cg_db = 20 * np.log10(abs(ci) / 1e-3 + 1e-18)
    irr_db = 20 * np.log10(abs(c_pos) / (abs(c_neg) + 1e-18))
    ph_deg = np.angle(cq / ci, deg=True)
    print(f"  6-Block Real-VCO RF FE PEX (TT): CG({fif*1e-6:+.2f} MHz) = {cg_db:+.2f} dB | ph(Q-I) = {ph_deg:+.2f} deg | IQ_IRR = {irr_db:.1f} dB", flush=True)


if __name__ == "__main__":
    band, vbp_est = test_vco_tt_points()
    vbp_lock, fvco_lock = test_closed_loop_pll(band)
    # Use locked VBP if within valid range, else estimated 785.664 MHz VBP
    vbp_use = vbp_lock if (not np.isnan(vbp_lock) and 0.9 <= vbp_lock <= 2.3) else vbp_est
    test_real_vco_6block_rffe(band, vbp_use)
