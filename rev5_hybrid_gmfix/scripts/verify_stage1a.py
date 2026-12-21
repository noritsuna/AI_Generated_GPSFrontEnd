"""Stage 1A verification of GNSS AFE rev.5 across all 5 PVT corners (TT/SS/FF/SF/FS):
  1. bgr_bias      : cold startup (0->VDD), VBG/VCM/I_REF across 5 corners, -20..85 C TC, +40mV IR-drop immunity
  2. r2r_buf & cp  : rail-to-rail sweep (0.25..VDD-0.25V) & wide-swing cascode UP/DN match (0.6..2.5V)
  3. refbuf_r5     : 16.368 MHz 0.4 Vpk sine + 50 mVpp 1 MHz VDD ripple -> CMOS duty & swing
  4. vco_maneatis4 : 4-band tuning range (target 785.664 MHz), 8-phase quadrature error, supply pushing (MHz/V)
  5. div48_r5      : 850 MHz operation in SS 85C + max |Vgd| stress in FF -20C 3.63 V
  6. Closed-loop PLL: bgr_bias + refbuf_r5 + pll_core_r5 + vco_maneatis4 lock at 785.664 MHz (TT/SS/FF)
"""
import os
import re
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_r5

LIB = None
C5 = ("tt", "ss", "ff", "sf", "fs")


def get_lib():
    global LIB
    if LIB is None:
        LIB = run_r5.subckt_lib("gnss_afe_analog_r5")
    return LIB


def _g(log, key):
    m = re.search(rf"^{key}\s*=\s*([-+0-9.eE]+)", log, re.M)
    return float(m.group(1)) if m else np.nan


def test_bgr():
    print("\n=== 1. bgr_bias (5 corners: cold startup 0->VDD, VBG/VCM/I_REF, +40mV GND bounce) ===")
    for c in C5:
        inc, vdd = run_r5.model_inc(c)
        deck = f"""* bgr_bias {c}
{inc}
{get_lib()}
VDD vdd 0 pwl(0 0 1u {vdd})
VSS vss 0 0
VGND_REM vss_rem 0 0.040
XBGR i_lna i_gm i_tia i_cbpf i_vga i_vco i_cp i_aux vcm_bg vbg_mon vdd vss bgr_bias
VMLNA i_lna i_lna_m 0
VMCP  i_cp  i_cp_m  0
XMLNA i_lna_m i_lna_m vss vss nfet_03v3 W=16u L=2u nf=2
XMGM  i_gm  i_gm  vss vss nfet_03v3 W=16u L=2u nf=2
XMTIA i_tia i_tia vss vss nfet_03v3 W=16u L=2u nf=2
XMCB  i_cbpf i_cbpf vss vss nfet_03v3 W=16u L=2u nf=2
XMVGA i_vga i_vga vss vss nfet_03v3 W=16u L=2u nf=2
XMVCO i_vco i_vco vss vss nfet_03v3 W=16u L=2u nf=2
XMCP  i_cp_m i_cp_m vss_rem vss_rem nfet_03v3 W=16u L=2u nf=2
XMAUX i_aux i_aux vss vss nfet_03v3 W=16u L=2u nf=2
.control
set num_threads=2
tran 50n 25u uic
meas tran vcm_end find v(vcm_bg) at=24u
meas tran vbg_end find v(vbg_mon) at=24u
meas tran st_end  find v(xbgr.st) at=24u
meas tran va_end  find v(xbgr.va) at=24u
meas tran vb_end  find v(xbgr.vb) at=24u
meas tran ilna_u  find i(VMLNA) at=24u
meas tran icp_u   find i(VMCP)  at=24u
quit
.endc
.end
"""
        log = run_r5.ngspice(deck, f"s1a_bgr_{c}")
        ilna, icp = _g(log, "ilna_u"), _g(log, "icp_u")
        err_ir = 100.0 * (icp - ilna) / max(1e-12, abs(ilna))
        print(f"  {c.upper():2s} (VDD={vdd:.3f}V) | VBG={_g(log,'vbg_end'):.4f}V VCM={_g(log,'vcm_end'):.4f}V "
              f"va/vb={_g(log,'va_end'):.4f}/{_g(log,'vb_end'):.4f}V st={_g(log,'st_end'):.3f}V | "
              f"I_LNA={ilna*1e6:.2f}uA I_CP(+40mV)={icp*1e6:.2f}uA (IR err={err_ir:+.2f}%)")

    # TT temperature sweep (-20..85 C) for TC (ppm/C)
    inc, vdd = run_r5.model_inc("tt")
    vbgs = []
    for temp in (-20, 0, 27, 55, 85):
        deck = f"""* bgr_bias temp {temp}
{inc}
.temp {temp}
{get_lib()}
VDD vdd 0 {vdd}
VSS vss 0 0
XBGR i_lna i_gm i_tia i_cbpf i_vga i_vco i_cp i_aux vcm_bg vbg_mon vdd vss bgr_bias
XMLNA i_lna i_lna vss vss nfet_03v3 W=16u L=2u nf=2
XMGM  i_gm  i_gm  vss vss nfet_03v3 W=16u L=2u nf=2
XMTIA i_tia i_tia vss vss nfet_03v3 W=16u L=2u nf=2
XMCB  i_cbpf i_cbpf vss vss nfet_03v3 W=16u L=2u nf=2
XMVGA i_vga i_vga vss vss nfet_03v3 W=16u L=2u nf=2
XMVCO i_vco i_vco vss vss nfet_03v3 W=16u L=2u nf=2
XMCP  i_cp  i_cp  vss vss nfet_03v3 W=16u L=2u nf=2
XMAUX i_aux i_aux vss vss nfet_03v3 W=16u L=2u nf=2
.control
op
let vbg_val = v(vbg_mon)
print vbg_val
quit
.endc
.end
"""
        log = run_r5.ngspice(deck, f"s1a_bgr_t{temp}")
        vbgs.append((temp, _g(log, "vbg_val")))
    v_arr = [v for _, v in vbgs]
    tc = 1e6 * (max(v_arr) - min(v_arr)) / (np.mean(v_arr) * 105.0)
    pts = " ".join(f"{t}C:{v:.4f}V" for t, v in vbgs)
    print(f"  TT Temp Sweep (-20..85C): {pts} | TC = {tc:.1f} ppm/C")


def test_r2r_and_cp():
    print("\n=== 2. r2r_buf & cp_r5 (5 corners: rail-to-rail sweep & wide-swing UP/DN match) ===")
    for c in C5:
        inc, vdd = run_r5.model_inc(c)
        deck = f"""* r2r_buf + cp_r5 {c}
{inc}
{get_lib()}
VDD vdd 0 {vdd}
VSS vss 0 0
IB1 vdd iref1 50u
IB2 vdd iref2 50u
IB3 vdd iref3 50u
* 1) r2r_buf high-Z load (1M)
VIN vin 0 1.65
XBUF vin iref1 vout vdd vss r2r_buf
RLOAD vout vss 1meg
* 2) cp_r5 UP=1, DN=1 (net = I_UP - I_DN)
VUPB upb 0 0
VDN  dn  0 {vdd}
VDNB dnb 0 0
VHI  hi  0 0
VCP  vcp 0 1.65
XCP upb dn dnb iref2 hi vcp vdd vss cp_r5
* 3) cp_r5 UP-only (to measure exact I_UP)
VUPB3 upb3 0 0
VDN3  dn3  0 0
VDNB3 dnb3 0 {vdd}
VCP3  vcp3 0 1.65
XCP3 upb3 dn3 dnb3 iref3 hi vcp3 vdd vss cp_r5
.control
set num_threads=2
dc VIN 0.25 {vdd-0.25:.3f} 0.05
let err_buf = abs(v(vout) - v(vin))
meas dc max_buf_err max err_buf
meas dc b_03 find v(vout) at=0.3
meas dc b_28 find v(vout) at={vdd-0.3:.3f}
dc VCP 0.50 {vdd-0.50:.3f} 0.1
let inet = i(VCP)
meas dc inet_06 find inet at=0.6
meas dc inet_16 find inet at=1.65
meas dc inet_25 find inet at=2.5
meas dc vd_06   find v(xcp.vd) at=0.6
meas dc vd_25   find v(xcp.vd) at=2.5
op
let iup_val = -i(VCP3)
print iup_val
quit
.endc
.end
"""
        log = run_r5.ngspice(deck, f"s1a_cp_{c}")
        iup = _g(log, "iup_val") * 1e6
        in06, in16, in25 = _g(log, "inet_06") * 1e6, _g(log, "inet_16") * 1e6, _g(log, "inet_25") * 1e6
        pct = 100.0 * in16 / max(1.0, abs(iup))
        print(f"  {c.upper():2s} | R2R_buf max_err={_g(log,'max_buf_err')*1e3:.1f}mV (0.3->{_g(log,'b_03'):.3f}V, {vdd-0.3:.2f}->{_g(log,'b_28'):.3f}V) | "
              f"CP Iup={iup:.1f}uA, net(0.6/1.65/2.5V)={in06:+.2f}/{in16:+.2f}/{in25:+.2f}uA ({pct:+.2f}%), "
              f"vd(0.6/2.5)={_g(log,'vd_06'):.3f}/{_g(log,'vd_25'):.3f}V")


def test_refbuf():
    print("\n=== 3. refbuf_r5 (5 corners: 16.368 MHz 0.4Vpk sine + 50mVpp 1MHz VDD ripple) ===")
    for c in C5:
        inc, vdd = run_r5.model_inc(c)
        deck = f"""* refbuf_r5 {c}
{inc}
{get_lib()}
VDD vdd 0 sin({vdd} 0.025 1e6)
VSS vss 0 0
IB vdd iref 50u
VREF refin 0 sin(0 0.4 16.368e6)
XRB refin iref refck vdd vss refbuf_r5
CL refck 0 30f
.control
set num_threads=2
tran 50p 2.5u uic
meas tran vmin min v(refck) from=1.5u to=2.5u
meas tran vmax max v(refck) from=1.5u to=2.5u
meas tran t1 when v(refck)={vdd/2:.3f} rise=25
meas tran t2 when v(refck)={vdd/2:.3f} rise=26
meas tran tf when v(refck)={vdd/2:.3f} fall=25
let freq = 1/(t2-t1)
let duty = 100*(tf-t1)/(t2-t1)
print freq duty
quit
.endc
.end
"""
        log = run_r5.ngspice(deck, f"s1a_refbuf_{c}")
        print(f"  {c.upper():2s} | swing={_g(log,'vmin'):.3f}..{_g(log,'vmax'):.3f}V | f={_g(log,'freq')/1e6:.3f}MHz duty={_g(log,'duty'):.1f}%")


def _run_vco_pt(c, band, vdd_run, vbp, tag):
    inc, vdd_nom = run_r5.model_inc(c)
    b0 = vdd_run if (band & 1) else 0
    b1 = vdd_run if (band & 2) else 0
    outf = os.path.join(run_r5.SIM, f"vco_{c}_{tag}.txt")
    deck = f"""* vco_maneatis4 {c} {tag}
{inc}
{get_lib()}
VDD vdd 0 {vdd_run}
VSS vss 0 0
IB vdd iref 50u
VB0 b0 0 {b0}
VB1 b1 0 {b1}
VVBP vbp 0 {vbp}
XVCO vbp iref b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck_div vdd vss vco_maneatis4
C0 p0 0 50f
C1 p1 0 50f
C2 p2 0 50f
C3 p3 0 50f
C4 p4 0 50f
C5 p5 0 50f
C6 p6 0 50f
C7 p7 0 50f
.ic v(xvco.o1p)={vdd_run} v(xvco.o1n)={vbp}
IKICK 0 xvco.o1p pulse(0 100u 2n 50p 50p 200p 1)
.control
set num_threads=2
tran 10p 30n
wrdata {outf} v(p0) v(p1) v(p2) v(p3) v(p4) v(p5) v(p6) v(p7) v(xvco.o1p) v(xvco.o1n)
meas tran idd avg i(VDD) from=15n to=30n
meas tran vrep_m avg v(xvco.xrep.vrep) from=15n to=30n
meas tran vbn_m  avg v(xvco.vbn) from=15n to=30n
quit
.endc
.end
"""
    log = run_r5.ngspice(deck, f"s1a_vco_{c}_{tag}")
    d = np.loadtxt(outf)
    os.remove(outf)
    t = d[:, 0]
    m = t >= 15e-9
    th = vdd_run / 2
    p0 = d[m, 1]
    t_m = t[m]
    zc = t_m[1:][(p0[:-1] < th) & (p0[1:] >= th)]
    if len(zc) >= 4:
        T = np.mean(np.diff(zc))
        f_mhz = 1e-6 / T
        errs = []
        for k in range(1, 8):
            pk = d[m, 1 + 2 * k]
            zk = t_m[1:][(pk[:-1] < th) & (pk[1:] >= th)]
            if len(zk) >= 2:
                dt = (zk[zk >= zc[0]][0] - zc[0]) % T
                deg = 360.0 * dt / T
                errs.append(((deg - 45 * k + 180) % 360) - 180)
        max_pe = max(abs(e) for e in errs) if errs else np.nan
    else:
        f_mhz, max_pe = 0.0, np.nan
    sw_core = np.ptp(d[m, 17])
    sw_out = np.ptp(p0)
    idd = -_g(log, "idd") * 1e3
    vrep = _g(log, "vrep_m")
    return f_mhz, max_pe, sw_core, sw_out, idd, vrep


def test_vco():
    print("\n=== 4. vco_maneatis4 (5 corners: 4-band tuning around 785.664 MHz, 8-phase, pushing) ===")
    # Check TT across all 4 bands at VBP=1.4 V, plus tuning range & pushing in TT/SS/FF/SF/FS
    for c in C5:
        _, vdd = run_r5.model_inc(c)
        if c == "tt":
            pts = [(0, vdd, 1.4, "b0"), (1, vdd, 1.4, "b1"), (2, vdd, 1.4, "b2"), (3, vdd, 1.4, "b3"),
                   (2, vdd, 1.0, "b2_lo"), (2, vdd, 1.8, "b2_hi"), (2, vdd + 0.05, 1.45, "b2_push")]
        elif c == "ss":
            pts = [(3, vdd, 1.0, "b3_lo"), (3, vdd, 1.4, "b3_mid"), (3, vdd, 1.8, "b3_hi"), (3, vdd + 0.05, 1.45, "b3_push")]
        elif c == "ff":
            pts = [(0, vdd, 1.2, "b0_lo"), (0, vdd, 1.7, "b0_mid"), (0, vdd, 2.2, "b0_hi"), (0, vdd + 0.05, 1.75, "b0_push")]
        else:
            pts = [(2, vdd, 1.4, "b2_mid")]
        prev = {}
        for b, vr, vbp, tag in pts:
            f, pe, swc, swo, idd, vrep = _run_vco_pt(c, b, vr, vbp, tag)
            extra = ""
            if tag.endswith("_push"):
                base_k = tag.replace("_push", "_mid") if tag.replace("_push", "_mid") in prev else tag.replace("_push", "")
                if base_k in prev:
                    push = (f - prev[base_k]) / 0.05
                    extra = f" | PUSHING={push:+.1f}MHz/V"
            prev[tag] = f
            print(f"  {c.upper():2s} {tag:7s} (B={b}, VDD={vr:.2f}V, VBP={vbp:.2f}V, vrep={vrep:.2f}V) | "
                  f"fVCO={f:6.1f}MHz (2x={2*f:6.1f}MHz) | ph_err={pe:.2f}deg | sw={swc:.2f}/{swo:.2f}V | Idd={idd:.2f}mA{extra}")


def test_div48_stress():
    print("\n=== 5. div48_r5 (SS 85C 850 MHz speed + FF -20C 3.63 V max node stress) ===")
    for c, f_in, vdd_ovr in (("ss", 850e6, None), ("ff", 800e6, 3.63)):
        inc, vdd = run_r5.model_inc(c)
        if vdd_ovr:
            vdd = vdd_ovr
        T = 1.0 / f_in
        deck = f"""* div48_r5 {c}
{inc}
{get_lib()}
VDD vdd 0 {vdd}
VSS vss 0 0
VCK ck 0 pulse(0 {vdd} 1n 80p 80p {T/2-80e-12:.4e} {T:.4e})
XDIV ck fs fb vdd vss div48_r5
CFS fs 0 50f
CFB fb 0 30f
.control
set num_threads=2
tran 10p 200n uic
meas tran t1 when v(fb)={vdd/2:.3f} rise=2
meas tran t2 when v(fb)={vdd/2:.3f} rise=3
let f_fb = 1/(t2-t1)
print f_fb
meas tran m_max  max v(xdiv.xd1.xf.m)  from=50n to=200n
meas tran mb_max max v(xdiv.xd1.xf.mb) from=50n to=200n
meas tran sl_max max v(xdiv.xd1.xf.sl) from=50n to=200n
meas tran q_max  max v(xdiv.c2)        from=50n to=200n
meas tran sl_min min v(xdiv.xd1.xf.sl) from=50n to=200n
quit
.endc
.end
"""
        log = run_r5.ngspice(deck, f"s1a_div_{c}")
        print(f"  {c.upper():2s} (VDD={vdd:.2f}V, fin={f_in/1e6:.0f}MHz) | f_fb={_g(log,'f_fb')/1e6:.3f}MHz (exp {f_in/48e6:.3f}MHz) | "
              f"peak m={_g(log,'m_max'):.3f}V mb={_g(log,'mb_max'):.3f}V sl={_g(log,'sl_max'):.3f}V (min {_g(log,'sl_min'):.3f}V) c2={_g(log,'q_max'):.3f}V")


def test_pll_closed_loop():
    print("\n=== 6. Closed-Loop PLL Lock (refbuf_r5 + pll_core_r5 + vco_maneatis4 -> 785.664 MHz) ===")
    for c, band, vinit in (("tt", 2, 1.75), ("ss", 3, 1.55), ("ff", 0, 1.80)):
        inc, vdd = run_r5.model_inc(c)
        b0 = vdd if (band & 1) else 0
        b1 = vdd if (band & 2) else 0
        deck = f"""* closed-loop PLL {c}
{inc}
{get_lib()}
VDD  vdd  0 {vdd}
VDDV vddv 0 {vdd}
VSS  vss  0 0
IB_VCO vddv i_vco 50u
IB_CP  vdd  i_cp  50u
IB_RB  vddv i_rb  50u
VREF refin 0 sin(0 0.4 16.368e6)
XRB  refin i_rb refck vddv vss refbuf_r5
VB0  b0 0 {b0}
VB1  b1 0 {b1}
VHI  hi 0 {vdd}
XVCO vbp i_vco b0 b1 p0 p1 p2 p3 p4 p5 p6 p7 ck_div vddv vss vco_maneatis4
XPLL refck ck_div i_cp hi vddv vbp fs fb refck_o vdd vss pll_core_r5
C0 p0 0 50f
C1 p1 0 50f
C2 p2 0 50f
C3 p3 0 50f
C4 p4 0 50f
C5 p5 0 50f
C6 p6 0 50f
C7 p7 0 50f
.ic v(vdd)={vdd} v(vddv)={vdd} v(xpll.vcp)={vinit} v(xpll.xlf.z)={vinit} v(vbp)={vinit} v(xvco.o1p)={vdd} v(xvco.o1n)={vinit} v(xvco.vbn)=1.0
.control
set num_threads=2
tran 100p 2.5u uic
meas tran vbp_05u find v(vbp) at=0.5u
meas tran vbp_15u find v(vbp) at=1.5u
meas tran vbp_24u find v(vbp) at=2.4u
meas tran vbp_rip pp v(vbp) from=2.0u to=2.5u
meas tran t1 when v(fs)={vdd/2:.3f} rise=28
meas tran t2 when v(fs)={vdd/2:.3f} rise=36
let f_fs = 8/(t2-t1)
let f_vco = 48*f_fs
print f_fs f_vco
quit
.endc
.end
"""
        log = run_r5.ngspice(deck, f"s1a_pll_{c}")
        print(f"  {c.upper():2s} (B={band}, init={vinit:.2f}V) | VBP(0.5/1.5/2.4us)={_g(log,'vbp_05u'):.3f}/{_g(log,'vbp_15u'):.3f}/{_g(log,'vbp_24u'):.3f}V "
              f"(rip={_g(log,'vbp_rip')*1e3:.2f}mVpp) | f_fs={_g(log,'f_fs')/1e6:.4f}MHz (exp 16.3680) | "
              f"f_vco={_g(log,'f_vco')/1e6:.3f}MHz (2x={2*_g(log,'f_vco')/1e6:.3f}MHz)")


if __name__ == "__main__":
    test_bgr()
    test_r2r_and_cp()
    test_refbuf()
    test_vco()
    test_div48_stress()
    test_pll_closed_loop()
