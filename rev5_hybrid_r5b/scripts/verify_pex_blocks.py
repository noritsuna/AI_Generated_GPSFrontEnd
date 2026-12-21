"""Block-level RC PEX verification suite for rev.5 hybrid (ngspice on Magic .pex.spice)."""
import os, sys, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_r5
import verify_stage1a as va
import verify_stage1b as vb

MAG = os.path.join(os.path.dirname(HERE), "layout", "mag")


def load_pex(cell):
    """Read Magic <cell>.pex.spice and return clean .subckt text + port order."""
    p = os.path.join(MAG, f"{cell}.pex.spice")
    txt = open(p).read().replace("\n+", " ")
    # Map Magic's known pnp_05p00x05p00 pdiffc-ring extraction quirk back to the exact foundry pnp_05p00x05p00
    txt = txt.replace("pnp_10p00x00p42", "pnp_05p00x05p00")
    m = re.search(r"^\.subckt\s+(\S+)\s+(.*)$", txt, re.M)
    assert m, f"No .subckt in {p}"
    ports = m.group(2).split()
    txt = re.sub(r"^\.subckt\s+\S+", f".subckt {cell}_pex", txt, count=1, flags=re.M)
    txt = re.sub(r"^\.ends\b.*$", ".ends", txt, flags=re.M)
    return txt, ports


def inst_pex(inst_name, cell, port_map, ports):
    """Build SPICE instance line matching Magic's exact extracted port order."""
    conns = []
    for p in ports:
        # Match case-insensitively against port_map
        hit = None
        for k, v in port_map.items():
            if k.lower() == p.lower():
                hit = v; break
        assert hit is not None, f"Missing port {p} for {cell} (have {list(port_map)})"
        conns.append(hit)
    return f"X{inst_name} " + " ".join(conns) + f" {cell}_pex"


def pex_group_d():
    print("\n=== PEX Group D: adc2b_r5 & afc_dac_r5 ===")
    # 1. adc2b_r5 PEX (TT, SS, FF 3.63V)
    adc_txt, adc_ports = load_pex("adc2b_r5")
    for c, vdd_ov in (("tt", None), ("ss", None), ("ff", 3.63)):
        inc, vdd = run_r5.model_inc(c)
        if vdd_ov: vdd = vdd_ov
        pm = dict(INP="inp", INN="inn", CLK="clk", IREF="iref", SIGN="sign", MAG="mag", VDD="vdd", VSS="vss")
        deck = f"""* PEX adc2b_r5 {c}
{inc}
{adc_txt}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 50u
VCLK clk 0 pulse(0 {vdd} 5n 0.2n 0.2n 30n 61.095n)
* Sweep differential input across all 4 levels starting from 0 V at t=0 (so AC caps CC1/CC2 bias at 0 V!)
VCM vcm 0 1.2
VDIF vdif 0 pwl(0 0 10n -0.25 180n -0.25 185n -0.06 365n -0.06 370n 0.06 550n 0.06 555n 0.25 750n 0.25)
EP inp vcm vdif 0 0.5
EN inn vcm vdif 0 -0.5
CL1 sign 0 20f
CL2 mag 0 20f
{inst_pex('ADC', 'adc2b_r5', pm, adc_ports)}
.control
set num_threads=2
tran 0.2n 750n
meas tran s0 find v(sign) at=160n
meas tran m0 find v(mag)  at=160n
meas tran s1 find v(sign) at=345n
meas tran m1 find v(mag)  at=345n
meas tran s2 find v(sign) at=530n
meas tran m2 find v(mag)  at=530n
meas tran s3 find v(sign) at=715n
meas tran m3 find v(mag)  at=715n
quit
.endc
.end
"""
        log = run_r5.ngspice(deck, f"pex_adc_{c}")
        g = lambda k: va._g(log, k)
        bits = [(int(g(f"s{k}") > vdd/2), int(g(f"m{k}") > vdd/2)) for k in range(4)]
        ok = (bits == [(0, 1), (0, 0), (1, 0), (1, 1)])
        print(f"  ADC PEX {c.upper()} (VDD={vdd:.2f}V) | 4-level (S,M)={bits} | {'PASS' if ok else 'FAIL'}")

    # 2. afc_dac_r5 PEX (256-code INL/DNL in TT/SS/FF)
    dac_txt, dac_ports = load_pex("afc_dac_r5")
    for c in ("tt", "ss", "ff"):
        inc, vdd = run_r5.model_inc(c)
        pm = dict(OUT="out", VDD="vdd", VSS="vss", **{f"D{k}": f"d{k}" for k in range(8)})
        # Sweep all 256 codes via PWL staircase (100 ns/step = 25.6 us) — actually 16 key codes + 256 DC steps via alter is super fast!
        # Let's do a fast 256-step PWL in one transient (200 ns/step -> 51.2 us) and sample at mid-step
        vsrcs = []
        for b in range(8):
            pts = []
            for code in range(256):
                val = vdd if ((code >> b) & 1) else 0.0
                t0 = code * 200e-9
                pts.append(f"{t0+1e-9:.9g} {val:.4g} {t0+199e-9:.9g} {val:.4g}")
            vsrcs.append(f"VD{b} d{b} 0 pwl(0 0 " + " ".join(pts) + ")")
        deck = f"""* PEX afc_dac_r5 {c}
{inc}
{dac_txt}
VDD vdd 0 {vdd}
VSS vss 0 0
""" + "\n".join(vsrcs) + f"""
CL out 0 100f
{inst_pex('DAC', 'afc_dac_r5', pm, dac_ports)}
.control
set num_threads=2
tran 5n 51.2u
wrdata {os.path.join(run_r5.SIM, f'pex_dac_{c}.dat')} v(out)
quit
.endc
.end
"""
        run_r5.ngspice(deck, f"pex_dac_{c}")
        dat = np.loadtxt(os.path.join(run_r5.SIM, f"pex_dac_{c}.dat"))
        t, vo = dat[:, 0], dat[:, 1]
        vals = np.array([np.interp((code + 0.8) * 200e-9, t, vo) for code in range(256)])
        lsb = (vals[-1] - vals[0]) / 255.0
        dnl = np.diff(vals) / lsb - 1.0
        inl = (vals - (vals[0] + np.arange(256) * lsb)) / lsb
        mono = bool(np.all(np.diff(vals) > 0))
        print(f"  DAC PEX {c.upper()} (VDD={vdd:.2f}V) | {vals[0]*1e3:.1f}mV..{vals[-1]:.3f}V | "
              f"max|DNL|={np.max(np.abs(dnl)):.3f} LSB | max|INL|={np.max(np.abs(inl)):.3f} LSB | mono={'YES' if mono else 'NO'}")


def pex_group_a():
    print("\n=== PEX Group A: bgr_bias, vc_win_r5, vco_maneatis4, pll_core_r5 ===")
    # 1. bgr_bias PEX (TT/SS/FF cold startup)
    bg_txt, bg_ports = load_pex("bgr_bias")
    for c in ("tt", "ss", "ff"):
        inc, vdd = run_r5.model_inc(c)
        pm = dict(VDD="vdd", VSS="vss", VCM_BG="vcm", VBG_MON="vbg",
                  I_LNA="ilna", I_GM="igm", I_TIA="itia", I_CBPF="icbpf",
                  I_VGA="ivga", I_VCO="ivco", I_CP="icp", I_AUX="iaux")
        loads = "\n".join(f"V{n} {n} 0 0.8" for n in ("ilna", "igm", "itia", "icbpf", "ivga", "ivco", "icp", "iaux"))
        deck = f"""* PEX bgr_bias {c}
{inc}
{bg_txt}
VDD vdd 0 pwl(0 0 2u {vdd})
VSS vss 0 0
{loads}
{inst_pex('BG', 'bgr_bias', pm, bg_ports)}
.control
set num_threads=2
tran 10n 25u uic
meas tran vbg_v find v(vbg) at=24u
meas tran vcm_v find v(vcm) at=24u
meas tran ilna_i find i(Vilna) at=24u
meas tran icp_i find i(Vicp) at=24u
quit
.endc
.end
"""
        log = run_r5.ngspice(deck, f"pex_bgr_{c}")
        g = lambda k: va._g(log, k)
        print(f"  BGR PEX {c.upper()} (VDD={vdd:.2f}V) | VBG={g('vbg_v'):.4f}V VCM={g('vcm_v'):.4f}V | "
              f"I_LNA={g('ilna_i')*1e6:.2f}uA I_CP={g('icp_i')*1e6:.2f}uA")

    # 2. vc_win_r5 PEX (TT/SS/FF)
    vw_txt, vw_ports = load_pex("vc_win_r5")
    for c in ("tt", "ss", "ff"):
        inc, vdd = run_r5.model_inc(c)
        pm = dict(IN="vin", IREF="iref", HI="hi", LO="lo", VDD="vdd", VSS="vss")
        deck = f"""* PEX vc_win_r5 {c}
{inc}
{vw_txt}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 50u
VIN vin 0 pwl(0 0.5 2u 2.5 4u 0.5)
{inst_pex('WIN', 'vc_win_r5', pm, vw_ports)}
.control
set num_threads=2
tran 2n 4u
meas tran t_hc when v(hi)={vdd/2:.3f} fall=1 from=0.1u to=2u
meas tran t_hs when v(hi)={vdd/2:.3f} rise=1 from=2u to=4u
meas tran t_ls when v(lo)={vdd/2:.3f} rise=1 from=0.1u to=2u
meas tran t_lc when v(lo)={vdd/2:.3f} fall=1 from=2u to=4u
meas tran v_hc find v(vin) at=t_hc
meas tran v_hs find v(vin) at=t_hs
meas tran v_ls find v(vin) at=t_ls
meas tran v_lc find v(vin) at=t_lc
quit
.endc
.end
"""
        log = run_r5.ngspice(deck, f"pex_vcwin_{c}")
        g = lambda k: va._g(log, k)
        print(f"  VC_WIN PEX {c.upper()} | HI={g('v_hs'):.3f}/{g('v_hc'):.3f}V | LO={g('v_ls'):.3f}/{g('v_lc'):.3f}V")

    # 3. vco_maneatis4 PEX (TT b2 + push, SS b3_lo ceiling, FF b0_mid/lo)
    vco_txt, vco_ports = load_pex("vco_maneatis4")
    cases = [
        ("tt", "b2_mid", 2, 1.40, 0.0),
        ("tt", "b2_push", 2, 1.45, 0.05),
        ("ss", "b3_lo", 3, 1.00, 0.0),
        ("ss", "b3_mid", 3, 1.40, 0.0),
        ("ff", "b0_lo", 0, 1.20, 0.0),
        ("ff", "b0_mid", 0, 1.70, 0.0),
    ]
    f_ref_tt = None
    for c, tag, band, vbp, dvdd in cases:
        inc, vdd = run_r5.model_inc(c)
        vdd_c = vdd + dvdd
        pm = dict(VBP="vbp", IREF="iref", B0="b0", B1="b1", CK_DIV="ck_div", VDD="vdd", VSS="vss",
                  **{f"P{k}": f"p{k}" for k in range(8)})
        loads = "\n".join(f"CL{k} p{k} 0 15f" for k in range(8))
        deck = f"""* PEX vco_maneatis4 {c} {tag}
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
set num_threads=2
tran 15p 35n uic
meas tran t1 when v(p0)={vdd_c/2:.3f} rise=1 from=15n to=34n
meas tran t2 when v(p0)={vdd_c/2:.3f} rise=6 from=15n to=34n
meas tran tp1 when v(p1)={vdd_c/2:.3f} rise=1 from=t1 to=34n
meas tran tp2 when v(p2)={vdd_c/2:.3f} rise=1 from=t1 to=34n
meas tran tp4 when v(p4)={vdd_c/2:.3f} rise=1 from=t1 to=34n
meas tran idd avg i(VDD) from=20n to=34n
quit
.endc
.end
"""
        log = run_r5.ngspice(deck, f"pex_vco_{c}_{tag}")
        g = lambda k: va._g(log, k)
        t1, t2 = g("t1"), g("t2")
        per = (t2 - t1) / 5.0 if (not np.isnan(t1) and not np.isnan(t2)) else np.nan
        fvco = 1e-6 / per if per > 0 else 0.0
        ph_err = max(abs((g("tp1") - t1) / per * 360 - 45),
                     abs((g("tp2") - t1) / per * 360 - 90),
                     abs((g("tp4") - t1) / per * 360 - 180)) if per > 0 else np.nan
        extra = ""
        if c == "tt" and tag == "b2_mid": f_ref_tt = fvco
        if c == "tt" and tag == "b2_push" and f_ref_tt:
            extra = f" | PUSHING={(fvco - f_ref_tt)/0.05:+.1f}MHz/V"
        print(f"  VCO PEX {c.upper()} {tag:7s} (B={band}, VBP={vbp:.2f}V) | fVCO={fvco:6.1f}MHz (2x={2*fvco:6.1f}MHz) | "
              f"ph_err={ph_err:.2f}deg | Idd={-g('idd')*1e3:.2f}mA{extra}")


def pex_group_b():
    print("\n=== PEX Group B: RF Front-End (lna_nc_r5 + rf_gm + pmix_iq + tia_if) ===")
    lna_t, lna_p = load_pex("lna_nc_r5")
    gm_t, gm_p = load_pex("rf_gm")
    mix_t, mix_p = load_pex("pmix_iq")
    tia_t, tia_p = load_pex("tia_if")
    for c in ("tt", "ss", "ff"):
        inc, vdd = run_r5.model_inc(c)
        flo = 785.664e6
        T = 1.0 / flo
        lo_src = "\n".join(
            f"VP{k} p{k} 0 pulse(0 {vdd} {k*T/8:.6e} 40e-12 40e-12 {T/2 - 40e-12:.6e} {T:.6e})"
            for k in range(8)
        )
        pm_lna = dict(RFIN="rfin", IREF="ilna", OUTP="lna_p", OUTN="lna_n", VDD="vdd", VSS="vss")
        pm_gm  = dict(INP="lna_p", INN="lna_n", IREF="igm", OUTP="gm_p", OUTN="gm_n", VDD="vdd", VSS="vss")
        pm_mix = dict(RFP="gm_p", RFN="gm_n", IFIP="mip", IFIN="min", IFQP="mqp", IFQN="mqn", VDD="vdd", VSS="vss",
                      **{f"P{k}": f"p{k}" for k in range(8)})
        pm_ti  = dict(INP="mip", INN="min", IREF="itiai", VCM="vcm", OUTP="ip", OUTN="in", VDD="vdd", VSS="vss")
        pm_tq  = dict(INP="mqp", INN="mqn", IREF="itiaq", VCM="vcm", OUTP="qp", OUTN="qn", VDD="vdd", VSS="vss")
        # 1. AC LNA check (AC-coupled RF input matching real external 50 ohm source)
        deck_ac = f"""* PEX RF FE AC {c}
{inc}
{lna_t}
{gm_t}
VDD vdd 0 {vdd}
VSS vss 0 0
IB1 vdd ilna 50u
IB2 vdd igm 50u
VRF rfsrc 0 dc 0 ac 1
RS rfsrc rf_ac 50
CAC rf_ac rfin 100p
{inst_pex('LNA', 'lna_nc_r5', pm_lna, lna_p)}
{inst_pex('GM', 'rf_gm', pm_gm, gm_p)}
.control
set num_threads=2
ac dec 20 100Meg 3G
let vg = db((v(lna_p)-v(lna_n))/v(rfin))
let s11 = db(2*v(rf_ac) - 1)
meas ac lna_g find vg at=1.57542G
meas ac s11_v find s11 at=1.57542G
quit
.endc
.end
"""
        log_ac = run_r5.ngspice(deck_ac, f"pex_rffe_ac_{c}")
        g = lambda k: va._g(log_ac, k)
        # 2. Transient 25% passive sub-harmonic downconversion (RF=1575.42 MHz, 1 mV peak -> 4.092 MHz IF)
        deck_tr = f"""* PEX RF FE TRAN {c}
{inc}
{lna_t}
{gm_t}
{mix_t}
{tia_t}
VDD vdd 0 {vdd}
VSS vss 0 0
VVCM vcm 0 1.15
IB1 vdd ilna 50u
IB2 vdd igm 50u
IB3 vdd itiai 50u
IB4 vdd itiaq 50u
VRF rfsrc 0 sin(0 2m 1575.42e6)
RS rfsrc rf_ac 50
CAC rf_ac rfin 100p
{lo_src}
{inst_pex('LNA', 'lna_nc_r5', pm_lna, lna_p)}
{inst_pex('GM', 'rf_gm', pm_gm, gm_p)}
{inst_pex('MIX', 'pmix_iq', pm_mix, mix_p)}
{inst_pex('TIAI', 'tia_if', pm_ti, tia_p)}
{inst_pex('TIAQ', 'tia_if', pm_tq, tia_p)}
.options rshunt=1e12 reltol=3e-3
.control
set num_threads=2
tran 80p 560n 310n uic
wrdata {os.path.join(run_r5.SIM, f'pex_rffe_{c}.dat')} v(ip)-v(in) v(qp)-v(qn)
quit
.endc
.end
"""
        run_r5.ngspice(deck_tr, f"pex_rffe_tr_{c}")
        dat = np.loadtxt(os.path.join(run_r5.SIM, f"pex_rffe_{c}.dat"))
        t, vi, vq = dat[:, 0], dat[:, 1], dat[:, 3]
        # Uniform resample over 1 exact IF cycle (244.38 ns) at end
        fif = 4.092e6
        t_end = t[-1]; t_start = t_end - 1.0 / fif
        ts = np.linspace(t_start, t_end, 2048, endpoint=False)
        vis = np.interp(ts, t, vi); vqs = np.interp(ts, t, vq)
        vis -= np.mean(vis); vqs -= np.mean(vqs)
        e_pos = np.exp(-1j * 2 * np.pi * fif * (ts - t_start))
        ci = 2 * np.mean(vis * e_pos); cq = 2 * np.mean(vqs * e_pos)
        c_pos = np.mean((vis + 1j * vqs) * e_pos)
        c_neg = np.mean((vis + 1j * vqs) * np.conj(e_pos))
        # Available RF source is 2 mV pk behind 50 ohm -> 1 mV pk into matched 50 ohm
        cg_db = 20 * np.log10(abs(ci) / 1e-3 + 1e-18)
        irr_db = 20 * np.log10(abs(c_pos) / (abs(c_neg) + 1e-18))
        ph_deg = np.angle(cq / ci, deg=True)
        print(f"  RF FE PEX {c.upper()} | LNA_G={g('lna_g'):.1f}dB S11={g('s11_v'):.1f}dB | "
              f"CG(+4.092M)={cg_db:.2f}dB | IQ_IRR={irr_db:.1f}dB | ph(Q-I)={ph_deg:+.1f}deg")


def pex_group_c():
    print("\n=== PEX Group C: gm_master_r5 + cbpf_biquad1/2 + vga_chain_r5 ===")
    gm_t, gm_p = load_pex("gm_master_r5")
    b1_t, b1_p = load_pex("cbpf_biquad1")
    b2_t, b2_p = load_pex("cbpf_biquad2")
    vg_t, vg_p = load_pex("vga_chain_r5")
    for c in ("tt", "ss", "ff"):
        inc, vdd = run_r5.model_inc(c)
        # 1. gm_master_r5 PEX -> locked VTN (NOMINAL 15-unit mode: BWK=VDD, BWN=0)
        pm_m = dict(REFCK="refck", IREF="iref", VCM="vcm", BWK="bwk", BWN="bwn", VTN="vtn", VDD="vdd", VSS="vss")
        T = 1.0 / 16.368e6
        deck_m = f"""* PEX gm_master_r5 {c}
{inc}
{gm_t}
VDD vdd 0 {vdd}
VSS vss 0 0
VVCM vcm 0 1.15
IB vdd iref 50u
VBWK bwk 0 {vdd}
VBWN bwn 0 0
VCK refck 0 pulse(0 {vdd} 0 1n 1n {T/2-1e-9:.6e} {T:.6e})
.ic v(vtn)=0.90
{inst_pex('GMM', 'gm_master_r5', pm_m, gm_p)}
.control
set num_threads=2
tran 10n 45u uic
meas tran vtn_avg avg v(vtn) from=35u to=45u
meas tran vtn_pp pp v(vtn) from=35u to=45u
quit
.endc
.end
"""
        log_m = run_r5.ngspice(deck_m, f"pex_gmm_{c}")
        vtn = va._g(log_m, "vtn_avg"); vrip = va._g(log_m, "vtn_pp")
        # 2. 4th-order CBPF PEX AC (+f vs -f) using locked VTN
        pm_1 = dict(INIP="inip", ININ="inin", INQP="inqp", INQN="inqn", VTN="vtn", VCM="vcm",
                    OUTIP="m1ip", OUTIN="m1in", OUTQP="m1qp", OUTQN="m1qn", VDD="vdd", VSS="vss")
        pm_2 = dict(INIP="m1ip", ININ="m1in", INQP="m1qp", INQN="m1qn", VTN="vtn", VCM="vcm",
                    OUTIP="oip", OUTIN="oin", OUTQP="oqp", OUTQN="oqn", VDD="vdd", VSS="vss")
        res_bp = {}
        for pol, qph in (("pos", -90), ("neg", +90)):
            deck_b = f"""* PEX CBPF {c} {pol}
{inc}
{b1_t}
{b2_t}
VDD vdd 0 {vdd}
VSS vss 0 0
VVCM vcm 0 1.15
VVTN vtn 0 {vtn:.5f}
VIP inip vcm dc 0 ac 0.5 0
VIN inin vcm dc 0 ac 0.5 180
VQP inqp vcm dc 0 ac 0.5 {qph}
VQN inqn vcm dc 0 ac 0.5 {qph+180}
{inst_pex('B1', 'cbpf_biquad1', pm_1, b1_p)}
{inst_pex('B2', 'cbpf_biquad2', pm_2, b2_p)}
.options rshunt=1e12 gmin=1e-11
.nodeset v(m1ip)=1.15 v(m1in)=1.15 v(m1qp)=1.15 v(m1qn)=1.15 v(oip)=1.15 v(oin)=1.15 v(oqp)=1.15 v(oqn)=1.15
.control
set num_threads=2
ac dec 30 200k 30Meg
let g = db(v(oip)-v(oin))
meas ac g4 find g at=4.092Meg
meas ac g12 find g at=12.276Meg
meas ac gpk max g from=1Meg to=8Meg
quit
.endc
.end
"""
            log_b = run_r5.ngspice(deck_b, f"pex_cbpf_{c}_{pol}")
            res_bp[pol] = (va._g(log_b, "g4"), va._g(log_b, "g12"), va._g(log_b, "gpk"))
        g4p, g12p, gpk = res_bp["pos"]
        g4n, _, _ = res_bp["neg"]
        # 3. VGA chain PEX (min & max gain + DCOC @ 1kHz)
        pm_v = dict(INP="inp", INN="inn", IREF="iref", OUTP="outp", OUTN="outn", VDD="vdd", VSS="vss",
                    G1A="g1a", G1B="g1b", G2A="g2a", G2B="g2b", G3A="g3a", G3B="g3b")
        vg_g = {}
        for mode, bits in (("min", (0,0,0,0,0,0)), ("max", (1,1,1,1,1,1))):
            bs = "\n".join(f"VG{nm} g{nm.lower()} 0 {vdd if bv else 0:.4f}"
                           for nm, bv in zip(("1A","1B","2A","2B","3A","3B"), bits))
            deck_v = f"""* PEX VGA {c} {mode}
{inc}
{vg_t}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 50u
{bs}
VIP inp 0 dc 1.15 ac 0.5 0
VIN inn 0 dc 1.15 ac 0.5 180
{inst_pex('VGA', 'vga_chain_r5', pm_v, vg_p)}
.control
set num_threads=2
ac dec 20 1k 20Meg
let g = db(v(outp)-v(outn))
meas ac g4 find g at=4.092Meg
meas ac g1k find g at=1k
quit
.endc
.end
"""
            log_v = run_r5.ngspice(deck_v, f"pex_vga_{c}_{mode}")
            vg_g[mode] = (va._g(log_v, "g4"), va._g(log_v, "g1k"))
        print(f"  IF PEX {c.upper()} | VTN={vtn:.4f}V (rip={vrip*1e3:.2f}mVpp) | "
              f"CBPF G(+4.09M)={g4p:.2f}dB pk={gpk:.2f}dB IRR={g4p-g4n:.1f}dB Alias={g4p-g12p:.1f}dB | "
              f"VGA min/max={vg_g['min'][0]:.1f}/{vg_g['max'][0]:.1f}dB DCOC@1k={vg_g['max'][0]-vg_g['max'][1]:.1f}dB")


if __name__ == "__main__":
    which = sys.argv[1:] or ["D"]
    for w in which:
        if w == "A": pex_group_a()
        elif w == "B": pex_group_b()
        elif w == "C": pex_group_c()
        elif w == "D": pex_group_d()
